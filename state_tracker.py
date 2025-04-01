import dataclasses
from langchain_community.llms import Ollama

@dataclasses.dataclass
class StateTracker:
   """
   Tracks the agent's state and location.
   """
   location: str = ""
   health: int = 100
   inventory: list = dataclasses.field(default_factory=list)

   def update_location(self, new_location: str):
       """Updates the agent's location."""
       self.location = new_location

   def add_to_inventory(self, item: str):
       """Adds an item to the agent's inventory."""
       self.inventory.append(item)

   def remove_from_inventory(self, item: str):
       """Removes an item from the agent's inventory."""
       if item in self.inventory:
           self.inventory.remove(item)
