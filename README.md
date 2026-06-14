# Playground Companion - Bloom Vision

An interactive computer vision application that overlays a beautiful, responsive cherry blossom tree on your webcam feed. By tracking hand gestures and facial expressions in real-time, the tree reacts dynamically:
- **Hand Palm Tracking**: Open and close your palm to make the pink cherry blossoms bloom.
- **Smile Tracking**: Smile to trigger a cascading shower of falling cherry blossom petals that drift and spin across the screen.

## Key Features

- **Dynamic Cherry Blossom tree**: A custom procedural tree structure with thin, elegant branches growing out of a textured grass surface.
- **Gesture-Based Blooming**: Controls the blossom states (from closed buds to fully open cherry blossoms) by detecting how open your palm is. 
- **Smile-Triggered Petal Cascade**: Measures the ratio between mouth width and eye distance. When a smile is detected, a realistic particle system of pink petals falls from the top of the screen, swaying and spinning.
- **Vibrant Contrast HUD**: Fades the webcam background slightly so the bright pastel pink (`#efa4c5`) flowers and green grass details pop off the screen.

## Installation

Ensure you have Python 3.8+ installed, then install the dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

To run the interactive visualizer:

```bash
python bloom_tree.py
```

### Controls:
- **Open Hand**: Blooms the cherry blossoms.
- **Smile**: Cascades falling petals.
- **`q` (Keyboard)**: Closes the webcam window and exits.

## File Structure

- `bloom_tree.py`: The core interactive webcam visualizer script.
- `requirements.txt`: Python package dependencies (`opencv-python` and `mediapipe`).
- `.gitignore`: Specifying ignored build caches and temporary environments.
