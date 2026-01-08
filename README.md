# Python Ecosystem Simulation 🐰🌱🦊

A real-time evolutionary simulation built with Python and Pygame. This project visualizes the delicate balance between predators (Foxes), prey (Rabbits), and resources (Grass), featuring a live data graph and genetic mutation logic.

**🔗 [View the Repository](https://github.com/WhiteSkyTK/Ecosystem-Sumulation)**

## 🧪 The Simulation

This isn't just a standard game of life; it simulates **Natural Selection**. 



### How it Works:
1.  **The Food Chain:**
    * **Grass:** Grows randomly on empty tiles.
    * **Rabbits:** Eat grass to gain energy. If they run out of energy, they die.
    * **Foxes:** Eat rabbits to gain energy. If they don't eat, they starve.
2.  **Evolution & Mutation:**
    * Every rabbit has a `speed` gene.
    * When rabbits breed, the baby inherits the parent's speed with a slight random **mutation**.
    * **The Trade-off:**  Faster rabbits escape foxes easily, but they burn energy much faster. Nature finds the balance!

## 🎮 Features

* **Live Graphing:** A real-time line chart tracking:
    * White Line: Rabbit Population
    * Red Line: Fox Population
    * Cyan Line: **Average Speed of Rabbits** (Watch this change as they evolve!)
* **Interactive Controls:**
    * **Sliders:** Adjust grass growth rate, breeding costs, and starvation speeds on the fly.
    * **Auto-Balance:** An AI script that attempts to save the ecosystem from total collapse.
* **Visual Feedback:** Rabbits change brightness based on their speed (Darker = Slower, Brighter = Faster).

## 🛠️ Installation & Run

### Prerequisites
You must have Python installed.

1.  **Install Pygame:**
    ```bash
    pip install pygame
    ```

2.  **Clone the Repo:**
    ```bash
    git clone [https://github.com/WhiteSkyTK/Ecosystem-Sumulation.git](https://github.com/WhiteSkyTK/Ecosystem-Sumulation.git)
    cd Ecosystem-Sumulation
    ```

3.  **Run the Simulation:**
    ```bash
    python main.py
    ```

## 🕹️ Controls

| Input | Action |
| :--- | :--- |
| **Mouse Click** | Interact with Sliders and Buttons |
| **Top Area** | The Simulation World |
| **Bottom Area** | Control Panel & Live Data Graph |

## 📊 The Math Behind Movement
The simulation uses a weighted movement probability to handle float-based speeds on a pixel grid.

```python
# If speed is 1.5, we move once guaranteed, 
# and have a 50% chance to move a second time.
moves_to_make = int(self.speed)
if random.random() < (self.speed - moves_to_make):
    moves_to_make += 1
🤝 Contributing
Feel free to fork this project and add new features like:

Water tiles 💧

New predators (Bears?) 🐻

DNA plotting

📜 License
Free to use for educational and personal projects.
