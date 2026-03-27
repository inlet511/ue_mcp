"""
Editor Tools for Unreal MCP.

This module provides tools for controlling the Unreal Editor viewport and other editor functionality.
"""

import logging
import os
from typing import Dict, List, Any, Optional

# Get logger
logger = logging.getLogger("UnrealMCP")

def get_actors_in_level(name_pattern: Optional[str] = None, actor_class: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get a list of all actors in the current level, optionally filtered by name and class.
    
    Args:
        name_pattern: Optional string pattern to filter actors by name (case-insensitive substring match)
        actor_class: Optional string to filter actors by class name (case-insensitive substring match)
        
    Returns:
        List of actor dictionaries
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.warning("Failed to connect to Unreal Engine")
            return []
            
        # We pass parameters to the command in case the server supports optimization,
        # but we also perform client-side filtering to be safe.
        params = {}
        if name_pattern:
            params["name_pattern"] = name_pattern
        if actor_class:
            params["actor_class"] = actor_class
            
        response = unreal.send_command("get_actors_in_level", params)
        
        if not response:
            logger.warning("No response from Unreal Engine")
            return []
            
        # Log the complete response for debugging
        logger.info(f"Complete response from Unreal: {response}")
        
        actors = []
        # Check response format
        if "result" in response and "actors" in response["result"]:
            actors = response["result"]["actors"]
        elif "actors" in response:
            actors = response["actors"]
        else:
            logger.warning(f"Unexpected response format: {response}")
            return []
            
        # Client-side filtering
        filtered_actors = []
        for actor in actors:
            # Handle if actor is just a string (name)
            if isinstance(actor, str):
                actor_name = actor
                actor_cls = "" # Can't know class if just string
                actor_obj = {"name": actor} # Wrap it
            else:
                actor_obj = actor
                # Try to get name from various keys
                actor_name = actor.get("Name", actor.get("name", ""))
                # Try to get class from various keys
                actor_cls = actor.get("Class", actor.get("class", actor.get("Type", actor.get("type", ""))))
            
            # Filter by name
            if name_pattern:
                if not actor_name or name_pattern.lower() not in actor_name.lower():
                    continue
                    
            # Filter by class
            if actor_class:
                if not actor_cls or actor_class.lower() not in actor_cls.lower():
                    continue
                    
            filtered_actors.append(actor_obj)
            
        logger.info(f"Found {len(filtered_actors)} actors matching criteria")
        return filtered_actors
        
    except Exception as e:
        logger.error(f"Error getting actors: {e}")
        return []

def find_actors_by_name(pattern: str) -> List[str]:
    """Find actors by name pattern."""
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.warning("Failed to connect to Unreal Engine")
            return []
            
        response = unreal.send_command("find_actors_by_name", {
            "pattern": pattern
        })
        
        if not response:
            return []
            
        return response.get("actors", [])
        
    except Exception as e:
        logger.error(f"Error finding actors: {e}")
        return []

def spawn_actor(
    name: str,
    actor_type: str,
    location: List[float] = [0.0, 0.0, 0.0],
    rotation: List[float] = [0.0, 0.0, 0.0]
) -> Dict[str, Any]:
    """Create a new actor in the current level.
    
    Args:
        name: The name to give the new actor (must be unique)
        actor_type: The type of actor to create (e.g. StaticMeshActor, PointLight)
        location: The [x, y, z] world location to spawn at
        rotation: The [pitch, yaw, roll] rotation in degrees
        
    Returns:
        Dict containing the created actor's properties
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
        
        # Ensure all parameters are properly formatted
        params = {
            "name": name,
            "type": actor_type.upper(),  # Make sure type is uppercase
            "location": location,
            "rotation": rotation
        }
        
        # Validate location and rotation formats
        for param_name in ["location", "rotation"]:
            param_value = params[param_name]
            if not isinstance(param_value, list) or len(param_value) != 3:
                logger.error(f"Invalid {param_name} format: {param_value}. Must be a list of 3 float values.")
                return {"success": False, "message": f"Invalid {param_name} format. Must be a list of 3 float values."}
            # Ensure all values are float
            params[param_name] = [float(val) for val in param_value]
        
        logger.info(f"Creating actor '{name}' of type '{actor_type}' with params: {params}")
        response = unreal.send_command("spawn_actor", params)
        
        if not response:
            logger.error("No response from Unreal Engine")
            return {"success": False, "message": "No response from Unreal Engine"}
        
        # Log the complete response for debugging
        logger.info(f"Actor creation response: {response}")
        
        # Handle error responses correctly
        if response.get("status") == "error":
            error_message = response.get("error", "Unknown error")
            logger.error(f"Error creating actor: {error_message}")
            return {"success": False, "message": error_message}
        
        return response
        
    except Exception as e:
        error_msg = f"Error creating actor: {e}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}

def delete_actor(name: str) -> Dict[str, Any]:
    """Delete an actor by name."""
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
            
        response = unreal.send_command("delete_actor", {
            "name": name
        })
        return response or {}
        
    except Exception as e:
        logger.error(f"Error deleting actor: {e}")
        return {}

def set_actor_transform(
    name: str,
    location: List[float]  = None,
    rotation: List[float]  = None,
    scale: List[float] = None
) -> Dict[str, Any]:
    """Set the transform of an actor."""
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
            
        params = {"name": name}
        if location is not None:
            params["location"] = location
        if rotation is not None:
            params["rotation"] = rotation
        if scale is not None:
            params["scale"] = scale
            
        response = unreal.send_command("set_actor_transform", params)
        return response or {}
        
    except Exception as e:
        logger.error(f"Error setting transform: {e}")
        return {}

def get_actor_properties(name: str) -> Dict[str, Any]:
    """Get all properties of an actor."""
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
            
        response = unreal.send_command("get_actor_properties", {
            "name": name
        })
        return response or {}
        
    except Exception as e:
        logger.error(f"Error getting properties: {e}")
        return {}

def set_actor_property(
    name: str,
    property_name: str,
    property_value: Any,
) -> Dict[str, Any]:
    """
    Set a property on an actor.
    
    Args:
        name: Name of the actor
        property_name: Name of the property to set
        property_value: Value to set the property to
        
    Returns:
        Dict containing response from Unreal with operation status
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
            
        response = unreal.send_command("set_actor_property", {
            "name": name,
            "property_name": property_name,
            "property_value": property_value
        })
        
        if not response:
            logger.error("No response from Unreal Engine")
            return {"success": False, "message": "No response from Unreal Engine"}
        
        logger.info(f"Set actor property response: {response}")
        return response
        
    except Exception as e:
        error_msg = f"Error setting actor property: {e}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}

def focus_viewport(
    target: str = None,
    location: List[float] = None,
    distance: float = 1000.0,
    orientation: List[float] = None
) -> Dict[str, Any]:
    """
    Focus the viewport on a specific actor or location.
    
    Args:
        target: Name of the actor to focus on (if provided, location is ignored)
        location: [X, Y, Z] coordinates to focus on (used if target is None)
        distance: Distance from the target/location
        orientation: Optional [Pitch, Yaw, Roll] for the viewport camera
        
    Returns:
        Response from Unreal Engine
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
            
        params = {}
        if target:
            params["target"] = target
        elif location:
            params["location"] = location
        
        if distance:
            params["distance"] = distance
            
        if orientation:
            params["orientation"] = orientation
            
        response = unreal.send_command("focus_viewport", params)
        return response or {}
        
    except Exception as e:
        logger.error(f"Error focusing viewport: {e}")
        return {"status": "error", "message": str(e)}

def spawn_blueprint_actor(
    blueprint_name: str,
    actor_name: str,
    location: List[float] = [0.0, 0.0, 0.0],
    rotation: List[float] = [0.0, 0.0, 0.0]
) -> Dict[str, Any]:
    """Spawn an actor from a Blueprint.
    
    Args:
        blueprint_name: Name of the Blueprint to spawn from
        actor_name: Name to give the spawned actor
        location: The [x, y, z] world location to spawn at
        rotation: The [pitch, yaw, roll] rotation in degrees
        
    Returns:
        Dict containing the spawned actor's properties
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
        
        # Ensure all parameters are properly formatted
        params = {
            "blueprint_name": blueprint_name,
            "actor_name": actor_name,
            "location": location or [0.0, 0.0, 0.0],
            "rotation": rotation or [0.0, 0.0, 0.0]
        }
        
        # Validate location and rotation formats
        for param_name in ["location", "rotation"]:
            param_value = params[param_name]
            if not isinstance(param_value, list) or len(param_value) != 3:
                logger.error(f"Invalid {param_name} format: {param_value}. Must be a list of 3 float values.")
                return {"success": False, "message": f"Invalid {param_name} format. Must be a list of 3 float values."}
            # Ensure all values are float
            params[param_name] = [float(val) for val in param_value]
        
        logger.info(f"Spawning blueprint actor with params: {params}")
        response = unreal.send_command("spawn_blueprint_actor", params)
        
        if not response:
            logger.error("No response from Unreal Engine")
            return {"success": False, "message": "No response from Unreal Engine"}
        
        logger.info(f"Spawn blueprint actor response: {response}")
        return response
        
    except Exception as e:
        error_msg = f"Error spawning blueprint actor: {e}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}

def import_asset(
    file_path: str,
    destination_path: str,
    import_type: str = "auto"
) -> Dict[str, Any]:
    """
    Import a 3D asset (FBX, OBJ, GLB) into Unreal Engine.
    
    Args:
        file_path: Full path to the file to import (e.g., "C:/Models/Enemy.fbx")
        destination_path: Destination path in Content Browser (e.g., "/Game/Characters/Enemies")
        import_type: Type of asset - "auto", "StaticMesh", or "SkeletalMesh" (default: "auto")
        
    Returns:
        Dict containing the imported asset path and metadata
    """
    from ..unreal_base import get_unreal_connection
    
    try:
        # Validate file exists
        if not os.path.exists(file_path):
            error_msg = f"File not found: {file_path}"
            logger.error(error_msg)
            return {"success": False, "message": error_msg}
        
        # Validate file extension
        valid_extensions = ['.fbx', '.obj', '.glb', '.gltf']
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in valid_extensions:
            error_msg = f"Unsupported file format: {file_ext}. Supported: {', '.join(valid_extensions)}"
            logger.error(error_msg)
            return {"success": False, "message": error_msg}
        
        unreal = get_unreal_connection()
        if not unreal:
            logger.error("Failed to connect to Unreal Engine")
            return {"success": False, "message": "Failed to connect to Unreal Engine"}
        
        params = {
            "file_path": file_path,
            "destination_path": destination_path,
            "import_type": import_type
        }
        
        logger.info(f"Importing asset from {file_path} to {destination_path}")
        response = unreal.send_command("import_asset", params)
        
        if not response:
            logger.error("No response from Unreal Engine")
            return {"success": False, "message": "No response from Unreal Engine"}
        
        logger.info(f"Asset import response: {response}")
        return response
        
    except Exception as e:
        error_msg = f"Error importing asset: {e}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}
