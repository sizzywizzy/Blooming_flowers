import cv2
import mediapipe as mp
import math
import time
import random

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Initialize MediaPipe Face Mesh for Smile Detection
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

class PetalParticle:
    """Class to manage individual falling cherry blossom petals."""
    def __init__(self, width):
        self.x = random.randint(0, width)
        self.y = -20
        self.vx = random.uniform(-1.74, 1.74) # Increased by 45%
        self.vy = random.uniform(2.9, 5.8)     # Increased by 45%
        self.size_w = random.randint(7, 11)
        self.size_h = random.randint(5, 8)
        self.angle = random.uniform(0, 360)
        self.spin = random.uniform(-4.35, 4.35) # Increased by 45%
        self.sway_speed = random.uniform(2.18, 4.35) # Increased by 45%
        self.sway_offset = random.uniform(0, 2 * math.pi)
        
    def update(self):
        # Update falling position with gravitational drift and sine-wave sway
        self.y += self.vy
        self.x += self.vx + math.sin(time.time() * self.sway_speed + self.sway_offset) * 0.7
        self.angle += self.spin
        
    def draw(self, img):
        # Draw a single cherry blossom petal in Hex #efa4c5
        petal_color = (197, 164, 239)   # BGR for #efa4c5
        outline_color = (157, 124, 199) # Slightly darker pink
        
        cv2.ellipse(img, (int(self.x), int(self.y)), (self.size_w, self.size_h), 
                    int(self.angle), 0, 360, petal_color, -1, cv2.LINE_AA)
        cv2.ellipse(img, (int(self.x), int(self.y)), (self.size_w, self.size_h), 
                    int(self.angle), 0, 360, outline_color, 1, cv2.LINE_AA)

def get_dist(p1, p2):
    """Calculate Euclidean distance between two points."""
    return ((p1.x - p2.x)**2 + (p1.y - p2.y)**2 + (p1.z - p2.z)**2)**0.5

def count_open_fingers(hand_landmarks):
    """Count how many fingers are extended, using wrist-to-joint ratio."""
    wrist = hand_landmarks.landmark[0]
    open_count = 0
    
    # 4 fingers: Index, Middle, Ring, Pinky
    # Compare tip distance to wrist vs PIP joint distance to wrist
    # If tip is further from the wrist than PIP, the finger is open.
    fingers = [
        (8, 6),   # Index
        (12, 10), # Middle
        (16, 14), # Ring
        (20, 18)  # Pinky
    ]
    
    for tip, pip in fingers:
        if get_dist(hand_landmarks.landmark[tip], wrist) > get_dist(hand_landmarks.landmark[pip], wrist):
            open_count += 1
            
    # Thumb: compare thumb tip (4) to thumb MCP (2) distance from wrist
    if get_dist(hand_landmarks.landmark[4], wrist) > get_dist(hand_landmarks.landmark[2], wrist):
        open_count += 1
        
    return open_count

def draw_tree(img, start_x, start_y, angle, length, depth, flower_positions):
    """Recursively draw a natural-looking tree branch structure with flowers along starting and middle branches."""
    if depth == 0:
        flower_positions.append((int(start_x), int(start_y)))
        return
    
    # Calculate end point of this branch
    end_x = start_x + length * math.cos(angle)
    end_y = start_y - length * math.sin(angle)
    
    # Thinner branches (thinner than before)
    thickness = int(depth * 1.3)
    if thickness < 1:
        thickness = 1
        
    # Draw branch (wood brown color in BGR: (38, 59, 92))
    cv2.line(img, (int(start_x), int(start_y)), (int(end_x), int(end_y)), (38, 59, 92), thickness)
    
    # Substitute the added leaves with a flower at the middle of the branch segment
    # Skip drawing a flower on the main trunk (depth == 5) to remove the flower at the bottom
    if depth < 5:
        mid_x = (start_x + end_x) / 2
        mid_y = (start_y + end_y) / 2
        flower_positions.append((int(mid_x), int(mid_y)))
    
    # Branching logic to look natural and slightly irregular
    if depth > 1:
        # Left branch
        draw_tree(img, end_x, end_y, angle - 0.38, length * 0.75, depth - 1, flower_positions)
        # Right branch
        draw_tree(img, end_x, end_y, angle + 0.38, length * 0.75, depth - 1, flower_positions)
        # Add a central branch occasionally
        if depth % 2 == 0:
            draw_tree(img, end_x, end_y, angle, length * 0.6, depth - 1, flower_positions)
    else:
        # Final twigs
        draw_tree(img, end_x, end_y, angle - 0.45, length * 0.7, depth - 1, flower_positions)
        draw_tree(img, end_x, end_y, angle + 0.45, length * 0.7, depth - 1, flower_positions)

def draw_flower(img, center, bloom_factor):
    """Draw a cherry blossom flower of color #efa4c5 that blooms based on bloom_factor (0.0 to 1.0)."""
    x, y = center
    
    # Hex #efa4c5 is BGR (197, 164, 239)
    petal_color = (197, 164, 239)
    outline_color = (157, 124, 199) # Slightly darker pink
    
    if bloom_factor <= 0.05:
        # Draw a tight closed pink bud
        cv2.circle(img, (x, y), 7, petal_color, -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), 7, outline_color, 1, cv2.LINE_AA)
        return
        
    # Draw minimal green leaves peaking out from behind the flower
    leaf_color = (60, 150, 60)
    leaf_outline = (40, 110, 40)
    leaf_len = int(12 * bloom_factor)
    leaf_width = int(5 * bloom_factor)
    
    # Leaf 1 (top-right side)
    angle1 = math.pi / 4
    lx1 = int(x + 10 * bloom_factor * math.cos(angle1))
    ly1 = int(y - 10 * bloom_factor * math.sin(angle1))
    cv2.ellipse(img, (lx1, ly1), (leaf_len, leaf_width), int(math.degrees(angle1)), 0, 360, leaf_color, -1, cv2.LINE_AA)
    cv2.ellipse(img, (lx1, ly1), (leaf_len, leaf_width), int(math.degrees(angle1)), 0, 360, leaf_outline, 1, cv2.LINE_AA)
    
    # Leaf 2 (bottom-left side)
    angle2 = 5 * math.pi / 4
    lx2 = int(x + 10 * bloom_factor * math.cos(angle2))
    ly2 = int(y - 10 * bloom_factor * math.sin(angle2))
    cv2.ellipse(img, (lx2, ly2), (leaf_len, leaf_width), int(math.degrees(angle2)), 0, 360, leaf_color, -1, cv2.LINE_AA)
    cv2.ellipse(img, (lx2, ly2), (leaf_len, leaf_width), int(math.degrees(angle2)), 0, 360, leaf_outline, 1, cv2.LINE_AA)
        
    # Cherry Blossom Petals (5 rounded/wide petals)
    num_petals = 5
    max_petal_len = 22
    max_petal_width = 14
    
    petal_len = max(1, int(max_petal_len * bloom_factor))
    petal_width = max(1, int(max_petal_width * bloom_factor))
    
    # Distance of petal center from the flower center
    petal_dist = int(11 * bloom_factor)
    
    # Draw petals
    for i in range(num_petals):
        angle_rad = i * (2 * math.pi / num_petals) - (math.pi / 2)
        angle_deg = int(math.degrees(angle_rad))
        
        px = int(x + petal_dist * math.cos(angle_rad))
        py = int(y + petal_dist * math.sin(angle_rad))
        
        # Draw filled rounded petal
        cv2.ellipse(img, (px, py), (petal_len, petal_width), angle_deg, 0, 360, petal_color, -1, cv2.LINE_AA)
        # Draw outline
        cv2.ellipse(img, (px, py), (petal_len, petal_width), angle_deg, 0, 360, outline_color, 1, cv2.LINE_AA)
        
    # Draw central cherry blossom filaments and anthers
    num_stamens = 6
    stamen_len = int(10 * bloom_factor)
    for i in range(num_stamens):
        stamen_angle = i * (2 * math.pi / num_stamens)
        sx = int(x + stamen_len * math.cos(stamen_angle))
        sy = int(y + stamen_len * math.sin(stamen_angle))
        
        # Filament (thin pink line)
        cv2.line(img, (x, y), (sx, sy), (170, 130, 210), 1, cv2.LINE_AA)
        # Anther (gold/yellow tip)
        cv2.circle(img, (sx, sy), 2, (100, 220, 255), -1, cv2.LINE_AA)

    # Draw central pistil (soft light-yellow/cream center)
    pistil_color = (200, 240, 255)
    pistil_r = int(3 + 2 * bloom_factor)
    cv2.circle(img, (x, y), pistil_r, pistil_color, -1, cv2.LINE_AA)

def draw_grass(img, width, height):
    """Draw a beautiful textured grass surface at the bottom."""
    # Soil base (dark green-brown)
    cv2.rectangle(img, (0, height - 15), (width, height), (25, 65, 30), -1)
    # Grass body
    cv2.rectangle(img, (0, height - 12), (width, height), (35, 95, 40), -1)
    
    # Draw individual grass blades
    for gx in range(0, width, 4):
        h = 7 + (gx % 9) # grass blade height
        tilt = (gx % 5) - 2
        cv2.line(img, (gx, height - 12), (gx + tilt, height - 12 - h), (45, 150, 70), 2, cv2.LINE_AA)

def main():
    # Attempt to start webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not access webcam. Please check your camera connection.")
        return

    # Set frame dimensions
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280) if hasattr(cv2, 'CAP_PROP_FRAME_WIDTH') else cap.set(3, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720) if hasattr(cv2, 'CAP_PROP_FRAME_HEIGHT') else cap.set(4, 720)

    # Initial frame capture to read correct width and height
    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to read from webcam.")
        return
        
    height, width, _ = frame.shape
    print(f"Webcam started successfully ({width}x{height}).")
    print("Show your hand to the camera to see the flowers bloom!")
    print("Press 'q' to exit.")

    bloom_factor = 0.0
    petal_particles = []
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        # Flip frame horizontally for natural mirror feel
        frame = cv2.flip(frame, 1)
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        results_face = face_mesh.process(rgb_frame)
        
        target_bloom = 0.0
        hand_detected = False
        
        if results.multi_hand_landmarks:
            hand_detected = True
            for hand_landmarks in results.multi_hand_landmarks:
                # Count extended fingers (0 to 5)
                open_count = count_open_fingers(hand_landmarks)
                
                # Determine target bloom based on open finger count
                if open_count <= 1:
                    target_bloom = 0.0
                elif open_count >= 4:
                    target_bloom = 1.0
                else:
                    target_bloom = (open_count - 1) / 3.0
                    
                # Optionally draw skeleton with subtle/clean cyan lines
                mp_drawing.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(255, 200, 0), thickness=2, circle_radius=3),
                    mp_drawing.DrawingSpec(color=(200, 255, 0), thickness=2, circle_radius=2)
                )
        
        # Smile detection logic using Face Mesh landmarks
        is_smiling = False
        smile_ratio = 0.0
        face_detected = False
        
        if results_face.multi_face_landmarks:
            face_detected = True
            for face_landmarks in results_face.multi_face_landmarks:
                # Mouth corner points
                p_left = face_landmarks.landmark[61]
                p_right = face_landmarks.landmark[291]
                # Eye outer points
                p_eye_left = face_landmarks.landmark[33]
                p_eye_right = face_landmarks.landmark[263]
                
                # Calculate Euclidean distances in 2D
                mouth_width = ((p_left.x - p_right.x)**2 + (p_left.y - p_right.y)**2)**0.5
                eye_dist = ((p_eye_left.x - p_eye_right.x)**2 + (p_eye_left.y - p_eye_right.y)**2)**0.5
                
                if eye_dist > 0:
                    smile_ratio = mouth_width / eye_dist
                    is_smiling = smile_ratio > 0.70
        
        # If smile is detected, spawn falling petals at the top of the screen
        if is_smiling:
            # Spawn 2-4 petals per frame
            for _ in range(random.randint(2, 4)):
                petal_particles.append(PetalParticle(width))
                
        # Update falling petals
        for petal in petal_particles[:]:
            petal.update()
            # Remove if off screen
            if petal.y > height + 20 or petal.x < -20 or petal.x > width + 20:
                petal_particles.remove(petal)
        
        # Smoothly interpolate the bloom factor for soft transitions
        # Adjusting the rate (0.174) controls the speed of blooming (increased by 45%)
        bloom_factor += (target_bloom - bloom_factor) * 0.174
        
        # Darken the background webcam feed slightly to make the tree and flowers pop
        # Creates a premium dark/vibrant contrast overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (20, 20, 20), -1)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        
        # Draw the tree structure
        # Starting point: bottom center
        # Depth: 5 levels (creates a larger, fuller tree with ~32 branches)
        # Length: scales with frame height (approx 28% of height)
        flower_positions = []
        tree_x = width // 2
        tree_y = height - 12 # Rooted slightly inside the grass
        tree_len = int(height * 0.28)
        draw_tree(frame, tree_x, tree_y, math.pi / 2, tree_len, 5, flower_positions)
        
        # Draw the grass surface so the tree trunk is rooted in it
        draw_grass(frame, width, height)
        
        # Draw flowers at the branch tips
        for pos in flower_positions:
            draw_flower(frame, pos, bloom_factor)
            
        # Draw falling petals (drawn after darkening overlay to keep them fully bright and popping!)
        for petal in petal_particles:
            petal.draw(frame)
            
        # Draw elegant HUD/UI info
        # Title
        cv2.putText(frame, "Playground Companion - Bloom Vision", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        
        # Status
        status_text = f"Bloom: {int(bloom_factor * 100)}%"
        if hand_detected:
            status_text += f" | Fingers: {open_count}"
        else:
            status_text += " | No Hand"
            
        if face_detected:
            status_text += f" | Smile: {'YES' if is_smiling else 'NO'} ({smile_ratio:.2f})"
        else:
            status_text += " | No Face Detected"
            
        cv2.putText(frame, status_text, (20, 75), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 220, 255) if is_smiling else (255, 255, 255), 2, cv2.LINE_AA)
        
        cv2.putText(frame, "Open hand to bloom | Smile to make petals fall | Press 'q' to exit", (20, height - 20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1, cv2.LINE_AA)
        
        # Display the result
        cv2.imshow("Playground Companion - Bloom Vision", frame)
        
        # Break loop with 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    face_mesh.close()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
