"""
Pet Database Module using Python dictionaries and list comprehensions
"""
import json
import os
from pathlib import Path

DB_FILE = Path("pets_database.json")

PET_DB = {
    "pets": [
        {
            "id": 1,
            "name": "Max",
            "species": "Dog",
            "breed": "Golden Retriever",
            "age": 3,
            "energy": "High",
            "size": "Large",
            "temperament": ["Friendly", "Active", "Loyal"],
            "adoption_fee": 250,
            "status": "Available"
        },
        {
            "id": 2,
            "name": "Luna",
            "species": "Cat",
            "breed": "Persian",
            "age": 2,
            "energy": "Low",
            "size": "Medium",
            "temperament": ["Calm", "Gentle", "Independent"],
            "adoption_fee": 200,
            "status": "Available"
        },
        {
            "id": 3,
            "name": "Buddy",
            "species": "Dog",
            "breed": "Beagle",
            "age": 4,
            "energy": "High",
            "size": "Medium",
            "temperament": ["Playful", "Curious", "Energetic"],
            "adoption_fee": 180,
            "status": "Available"
        },
        {
            "id": 4,
            "name": "Whiskers",
            "species": "Cat",
            "breed": "Siamese",
            "age": 1,
            "energy": "High",
            "size": "Small",
            "temperament": ["Vocal", "Active", "Social"],
            "adoption_fee": 220,
            "status": "Available"
        },
        {
            "id": 5,
            "name": "Rocky",
            "species": "Dog",
            "breed": "Bulldog",
            "age": 5,
            "energy": "Low",
            "size": "Medium",
            "temperament": ["Calm", "Friendly", "Stubborn"],
            "adoption_fee": 300,
            "status": "Available"
        },
        {
            "id": 6,
            "name": "Mittens",
            "species": "Cat",
            "breed": "Maine Coon",
            "age": 3,
            "energy": "Medium",
            "size": "Large",
            "temperament": ["Gentle", "Friendly", "Playful"],
            "adoption_fee": 280,
            "status": "Available"
        },
        {
            "id": 7,
            "name": "Charlie",
            "species": "Dog",
            "breed": "Poodle",
            "age": 2,
            "energy": "Medium",
            "size": "Medium",
            "temperament": ["Intelligent", "Active", "Friendly"],
            "adoption_fee": 240,
            "status": "Available"
        },
        {
            "id": 8,
            "name": "Shadow",
            "species": "Cat",
            "breed": "British Shorthair",
            "age": 4,
            "energy": "Low",
            "size": "Medium",
            "temperament": ["Calm", "Independent", "Quiet"],
            "adoption_fee": 210,
            "status": "Available"
        }
    ]
}

def search_pets_tool(species=None, energy=None, size=None, max_age=None, include_user_pets=True):
    """
    Search pets using list comprehensions and dictionary filtering
    
    Args:
        species: Filter by species (Dog/Cat)
        energy: Filter by energy level (High/Medium/Low)
        size: Filter by size (Small/Medium/Large)
        max_age: Maximum age filter
        include_user_pets: Whether to include user-added pets (default True)
    
    Returns:
        List of matching pet dictionaries
    """
    load_database()
    pets = PET_DB["pets"]
    
    matches = [
        pet for pet in pets
        if (species is None or pet.get("species", "").lower() == species.lower())
        and (energy is None or pet.get("energy", "").lower() == energy.lower())
        and (size is None or pet.get("size", "").lower() == size.lower())
        and (max_age is None or pet.get("age", 999) <= max_age)
        and (include_user_pets or pet.get("status") == "Available")
    ]
    
    return matches

def get_pet_by_id(pet_id):
    """Get a specific pet by ID using dictionary lookup"""
    pets_dict = {pet["id"]: pet for pet in PET_DB["pets"]}
    return pets_dict.get(pet_id)

def get_pets_by_breed(breed):
    """Get pets by breed using list comprehension"""
    return [pet for pet in PET_DB["pets"] if pet.get("breed", "").lower() == breed.lower()]

def get_statistics():
    """Get database statistics using dictionary comprehension and list comprehensions"""
    pets = PET_DB["pets"]
    
    stats = {
        "total_pets": len(pets),
        "by_species": {
            species: len([p for p in pets if p.get("species") == species])
            for species in set(p.get("species") for p in pets)
        },
        "by_energy": {
            energy: len([p for p in pets if p.get("energy") == energy])
            for energy in set(p.get("energy") for p in pets)
        },
        "average_age": sum(p.get("age", 0) for p in pets) / len(pets) if pets else 0,
        "average_fee": sum(p.get("adoption_fee", 0) for p in pets) / len(pets) if pets else 0
    }
    
    return stats

def load_database():
    """Load pet database from JSON file if it exists"""
    global PET_DB
    if DB_FILE.exists():
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                PET_DB = json.load(f)
        except Exception as e:
            print(f"Error loading database: {e}")
    return PET_DB

def save_database():
    """Save pet database to JSON file"""
    try:
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(PET_DB, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving database: {e}")
        return False

def add_pet(name, species, breed, age, energy, size, temperament=None, adoption_fee=0, status="User Added"):
    """
    Add a new pet to the database using dictionary operations.
    
    Args:
        name: Pet's name
        species: Dog or Cat
        breed: Breed name
        age: Age in years
        energy: High, Medium, or Low
        size: Small, Medium, or Large
        temperament: List of temperament traits (optional)
        adoption_fee: Adoption fee (default 0 for user pets)
        status: Status (default "User Added")
    
    Returns:
        Dictionary with success status and new pet ID
    """
    load_database()
    
    existing_ids = [p.get("id", 0) for p in PET_DB["pets"]]
    next_id = max(existing_ids) + 1 if existing_ids else 1
    
    if isinstance(temperament, str):
        temperament = [t.strip() for t in temperament.split(",") if t.strip()]
    elif temperament is None:
        temperament = []
    
    new_pet = {
        "id": next_id,
        "name": name,
        "species": species,
        "breed": breed,
        "age": int(age),
        "energy": energy,
        "size": size,
        "temperament": temperament,
        "adoption_fee": int(adoption_fee) if adoption_fee else 0,
        "status": status
    }
    
    PET_DB["pets"].append(new_pet)
    
    if save_database():
        return {"success": True, "pet_id": next_id, "pet": new_pet}
    else:
        return {"success": False, "error": "Failed to save database"}

def delete_pet(pet_id):
    """
    Delete a pet from the database using list comprehension.
    
    Args:
        pet_id: ID of pet to delete
    
    Returns:
        Dictionary with success status
    """
    load_database()
    
    original_count = len(PET_DB["pets"])
    PET_DB["pets"] = [p for p in PET_DB["pets"] if p.get("id") != pet_id]
    
    if len(PET_DB["pets"]) < original_count:
        if save_database():
            return {"success": True, "message": f"Pet {pet_id} deleted successfully"}
        else:
            return {"success": False, "error": "Failed to save database"}
    else:
        return {"success": False, "error": f"Pet with ID {pet_id} not found"}

def get_all_pets():
    """Get all pets from database"""
    load_database()
    return PET_DB["pets"]

load_database()

