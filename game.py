import random
from datetime import datetime

class Game:
    def __init__(self):
        self.player = None
        self.money = 0
        self.location = "house"
        self.inventory = []
        self.house_items = []
        self.camera_view = "first_person"  # or "third_person"
        self.current_day = 1
        self.forest_items = []
        self.town_items = []

        # Character options
        self.characters = ["Knight", "Wizard", "Archer", "Explorer"]

        # Possible precious items with their values
        self.precious_items = [
            ("Diamond", 100),
            ("Ruby", 80),
            ("Emerald", 75),
            ("Gold Coin", 50),
            ("Silver Coin", 30),
            ("Pearl", 60),
            ("Sapphire", 70),
            ("Ancient Artifact", 120),
            ("Rare Flower", 40),
            ("Crystal", 55)
        ]

        # House furniture items
        self.furniture_store = {
            "Bed": 150,
            "Table": 100,
            "Chair": 50,
            "Lamp": 40,
            "Bookshelf": 120,
            "Rug": 80,
            "Painting": 90,
            "Couch": 200
        }

    def start_game(self):
        print("=" * 50)
        print("WELCOME TO THE TREASURE HUNTER GAME!")
        print("=" * 50)
        self.choose_character()
        self.spawn_daily_items()
        self.main_loop()

    def choose_character(self):
        print("\nChoose your character:")
        for i, char in enumerate(self.characters, 1):
            print(f"{i}. {char}")

        while True:
            try:
                choice = int(input("\nEnter character number: "))
                if 1 <= choice <= len(self.characters):
                    self.player = self.characters[choice - 1]
                    print(f"\nYou chose {self.player}!")
                    break
                else:
                    print("Invalid choice. Try again.")
            except ValueError:
                print("Please enter a number.")

    def spawn_daily_items(self):
        # Generate 3-5 random items for forest
        self.forest_items = random.sample(self.precious_items, random.randint(3, 5))
        # Generate 3-5 random items for town
        self.town_items = random.sample(self.precious_items, random.randint(3, 5))
        print(f"\n[Day {self.current_day}: New precious items have appeared!]")

    def show_status(self):
        print(f"\n💰 Money: ${self.money} | Location: {self.location.upper()} | Character: {self.player} | Day: {self.current_day}")

    def show_location(self):
        print("\n" + "=" * 50)
        if self.location == "house":
            print("🏠 YOU ARE IN YOUR HOUSE")
            if self.house_items:
                print(f"Your house has: {', '.join(self.house_items)}")
            else:
                print("Your house is empty.")
        elif self.location == "forest":
            print("🌲 YOU ARE IN THE FOREST")
            if self.forest_items:
                print("\nPrecious items here:")
                for i, (item, value) in enumerate(self.forest_items, 1):
                    print(f"  {i}. {item} (worth ${value})")
            else:
                print("No items left in the forest today.")
        elif self.location == "town":
            print("🏘️  YOU ARE IN THE TOWN")
            if self.town_items:
                print("\nPrecious items here:")
                for i, (item, value) in enumerate(self.town_items, 1):
                    print(f"  {i}. {item} (worth ${value})")
            else:
                print("No items left in town today.")
        elif self.location == "sell_store":
            print("🏪 YOU ARE IN THE SELLING STORE")
            if self.inventory:
                print("\nYour inventory:")
                for i, (item, value) in enumerate(self.inventory, 1):
                    print(f"  {i}. {item} (worth ${value})")
            else:
                print("Your inventory is empty.")
        elif self.location == "furniture_store":
            print("🛋️  YOU ARE IN THE FURNITURE STORE")
            print("\nItems for sale:")
            for i, (item, price) in enumerate(self.furniture_store.items(), 1):
                print(f"  {i}. {item} - ${price}")
        print("=" * 50)

    def collect_item(self):
        if self.location == "forest" and self.forest_items:
            print("\nEnter item number to collect (or 0 to cancel):")
            try:
                choice = int(input("> "))
                if choice > 0 and choice <= len(self.forest_items):
                    item = self.forest_items.pop(choice - 1)
                    self.inventory.append(item)
                    print(f"You collected {item[0]}!")
            except ValueError:
                print("Invalid input.")
        elif self.location == "town" and self.town_items:
            print("\nEnter item number to collect (or 0 to cancel):")
            try:
                choice = int(input("> "))
                if choice > 0 and choice <= len(self.town_items):
                    item = self.town_items.pop(choice - 1)
                    self.inventory.append(item)
                    print(f"You collected {item[0]}!")
            except ValueError:
                print("Invalid input.")
        else:
            print("Nothing to collect here.")

    def sell_items(self):
        if not self.inventory:
            print("You have nothing to sell!")
            return

        print("\nEnter item number to sell (or 0 to cancel):")
        try:
            choice = int(input("> "))
            if choice > 0 and choice <= len(self.inventory):
                item = self.inventory.pop(choice - 1)
                self.money += item[1]
                print(f"You sold {item[0]} for ${item[1]}!")
        except ValueError:
            print("Invalid input.")

    def buy_furniture(self):
        if self.money <= 0:
            print("You don't have enough money!")
            return

        print("\nEnter item number to buy (or 0 to cancel):")
        furniture_list = list(self.furniture_store.items())
        try:
            choice = int(input("> "))
            if choice > 0 and choice <= len(furniture_list):
                item_name, price = furniture_list[choice - 1]
                if self.money >= price:
                    self.money -= price
                    self.house_items.append(item_name)
                    print(f"You bought {item_name} for ${price}!")
                else:
                    print(f"Not enough money! You need ${price} but have ${self.money}.")
        except ValueError:
            print("Invalid input.")

    def toggle_camera(self):
        if self.camera_view == "first_person":
            self.camera_view = "third_person"
            print("\n[Camera switched to THIRD PERSON view - viewing from behind your character]")
        else:
            self.camera_view = "first_person"
            print("\n[Camera switched to FIRST PERSON view - viewing through your character's eyes]")

    def next_day(self):
        self.current_day += 1
        self.spawn_daily_items()

    def main_loop(self):
        print("\n" + "=" * 50)
        print("CONTROLS:")
        print("W - Move North (Forest)")
        print("A - Move West (Selling Store)")
        print("S - Move South (House)")
        print("D - Move East (Furniture Store)")
        print("(Town is accessible from multiple directions)")
        print("Q - Sell item")
        print("E - Buy/Collect item")
        print("X - Toggle camera view")
        print("N - Next day")
        print("ESC - Quit game")
        print("=" * 50)

        while True:
            self.show_status()
            self.show_location()

            command = input("\nWhat do you want to do? ").lower().strip()

            if command == "w":
                self.location = "forest"
            elif command == "a":
                self.location = "sell_store"
            elif command == "s":
                self.location = "house"
            elif command == "d":
                self.location = "furniture_store"
            elif command == "3":
                self.location = "town"
            elif command == "q":
                if self.location == "sell_store":
                    self.sell_items()
                else:
                    print("You need to be at the selling store to sell items!")
            elif command == "e":
                if self.location == "furniture_store":
                    self.buy_furniture()
                elif self.location in ["forest", "town"]:
                    self.collect_item()
                else:
                    print("Nothing to buy or collect here!")
            elif command == "x":
                self.toggle_camera()
            elif command == "n":
                self.next_day()
            elif command == "esc":
                print("\nThanks for playing!")
                break
            else:
                print("Invalid command. Try again.")

if __name__ == "__main__":
    game = Game()
    game.start_game()
