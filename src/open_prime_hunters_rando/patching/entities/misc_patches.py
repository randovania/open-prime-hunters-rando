from typing import TYPE_CHECKING

from open_prime_hunters_rando.parsing.file_manager import FileManager
from open_prime_hunters_rando.parsing.formats.entities.entity_types.area_volume import AreaVolume
from open_prime_hunters_rando.parsing.formats.entities.entity_types.enemy_spawn import EnemySpawn
from open_prime_hunters_rando.parsing.formats.entities.entity_types.object import Object
from open_prime_hunters_rando.parsing.formats.entities.entity_types.trigger_volume import (
    TriggerVolume,
    TriggerVolumeType,
)
from open_prime_hunters_rando.parsing.formats.entities.enum import Message

if TYPE_CHECKING:
    from open_prime_hunters_rando.parsing.formats.entities.base_entity import Entity


def misc_patches(file_manager: FileManager) -> None:
    _disable_message_prompts(file_manager)
    _move_data_shrine_01_fight_trigger(file_manager)
    _add_area_intro_message_oubliette_gateway(file_manager)
    _respawn_data_shrine_03_alimbic_turrets(file_manager)
    _add_custom_subterranean_platform_trigger(file_manager)
    _auto_activate_sic_transit_door_locking_trigger(file_manager)


def _disable_message_prompts(file_manager: FileManager) -> None:
    message_prompts_per_room = {
        "Celestial Archives": {
            "Celestial Gateway": [8, 24],  # Scan Visor and Enter Ship
            "Data Shrine 01": [54, 56],  # Unknown ship and Enter Morph Ball
            "Fan Room Beta": [8],  # Slench presence
        }
    }
    for area_name, room_names in message_prompts_per_room.items():
        for room_name, message_prompts in room_names.items():
            entity_file = file_manager.get_entity_file(area_name, room_name)
            for message_prompt in message_prompts:
                entity: Entity = entity_file.get_entity(message_prompt)
                assert isinstance(entity, TriggerVolume | AreaVolume)
                entity.active = False


def _move_data_shrine_01_fight_trigger(file_manager: FileManager) -> None:
    entity_file = file_manager.get_entity_file("Celestial Archives", "Data Shrine 01")

    # Fight normally starts by scanning the Artifact Shield
    artifact_shield = entity_file.get_entity(48, Object)
    artifact_shield.scan_message_target = -1
    artifact_shield.scan_message = Message.NONE

    # Move the fight trigger to the scan below the Artifact Shield
    lower_scan = entity_file.get_entity(52, Object)
    lower_scan.scan_message_target = 43
    lower_scan.scan_message = Message.TRIGGER


def _add_area_intro_message_oubliette_gateway(file_manager: FileManager) -> None:
    entity_file = file_manager.get_entity_file("Oubliette", "Oubliette Gateway")

    # Add the message overlay to the trigger that activates the camera sequence
    trigger = entity_file.get_entity(18, TriggerVolume)
    trigger.child_message = Message.SHOW_OVERLAY
    trigger.child_message_param1 = 80
    trigger.child_message_param2 = 90


def _respawn_data_shrine_03_alimbic_turrets(file_manager: FileManager) -> None:
    entity_file = file_manager.get_entity_file("Celestial Archives", "Data Shrine 03")

    # The Alimbic Turrets will now respawn when renentering the room preventing a potential softlock
    turret_ids = [8, 16]
    for turret_id in turret_ids:
        turret = entity_file.get_entity(turret_id, EnemySpawn)
        turret.always_active = True


def _add_custom_subterranean_platform_trigger(file_manager: FileManager) -> None:
    entity_file = file_manager.get_entity_file("Arcterra", "Subterranean")

    current_trigger = entity_file.get_entity(33, TriggerVolume)

    # Add a new trigger that activates the platform so it never fails on post-boss layers
    new_trigger = TriggerVolume.create(
        node_name="rmMain",
        layer_state=current_trigger.layer_state,
        subtype=TriggerVolumeType.AUTOMATIC,
        active=False,
        always_active=False,
        deactivate_after_use=False,
        parent_id=4,
        parent_message=Message.PLATFORM_WAKEUP,
    )
    entity_file.append_entity(new_trigger)

    current_trigger.child_id = new_trigger.entity_id
    current_trigger.child_message = Message.ACTIVATE


def _auto_activate_sic_transit_door_locking_trigger(file_manager: FileManager) -> None:
    entity_file = file_manager.get_entity_file("Arcterra", "Sic Transit")

    # Automatically activate the door locking trigger from anywhere in the room rather from the entrance
    door_locking_trigger = entity_file.get_entity(20, TriggerVolume)
    door_locking_trigger.subtype = TriggerVolumeType.AUTOMATIC
