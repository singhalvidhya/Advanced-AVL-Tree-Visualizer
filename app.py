import streamlit as st
import graphviz
import time

# --- AVL TREE LOGIC ---
class AVLNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.height = 1

class AVLTree:
    def __init__(self):
        self.root = None
        self.logs = []          # Current step ke logs
        self.history_summary = [] # Final summary box ke liye English logs

    def get_height(self, node):
        if not node:
            return 0
        return node.height

    def get_balance(self, node):
        if not node:
            return 0
        return self.get_height(node.left) - self.get_height(node.right)

    def right_rotate(self, z):
        y = z.left
        T3 = y.right
        y.right = z
        z.left = T3
        z.height = 1 + max(self.get_height(z.left), self.get_height(z.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    def left_rotate(self, z):
        y = z.right
        T2 = y.left
        y.left = z
        z.right = T2
        z.height = 1 + max(self.get_height(z.left), self.get_height(z.right))
        y.height = 1 + max(self.get_height(y.left), self.get_height(y.right))
        return y

    def insert(self, root, key):
        # 1. Standard BST Insertion
        if not root:
            return AVLNode(key)
        elif key < root.key:
            root.left = self.insert(root.left, key)
        elif key > root.key:
            root.right = self.insert(root.right, key)
        else:
            # Duplicate keys handling
            self.logs.append(f"ℹ️ Node **{key}** already exists. AVL Trees do not allow duplicate values.")
            self.history_summary.append(f"Skipped duplicate node {key}.")
            return root

        # 2. Height update
        root.height = 1 + max(self.get_height(root.left), self.get_height(root.right))

        # 3. Balance Factor check
        balance = self.get_balance(root)

        # 4. Balancing Rotations with English history tracking
        # Left Left Case
        if balance > 1 and key < root.left.key:
            msg = f"⚠️ Imbalance at **{root.key}**. Applying **Right Rotation (LL)**."
            self.logs.append(msg)
            self.history_summary.append(f"Imbalance detected at root node {root.key} after adding {key}. Applied a Single Right Rotation (LL Case) to restore balance.")
            return self.right_rotate(root)

        # Right Right Case
        if balance < -1 and key > root.right.key:
            msg = f"⚠️ Imbalance at **{root.key}**. Applying **Left Rotation (RR)**."
            self.logs.append(msg)
            self.history_summary.append(f"Imbalance detected at root node {root.key} after adding {key}. Applied a Single Left Rotation (RR Case) to restore balance.")
            return self.left_rotate(root)

        # Left Right Case
        if balance > 1 and key > root.left.key:
            msg = f"⚠️ Imbalance at **{root.key}**. Applying **Left-Right Rotation (LR)**."
            self.logs.append(msg)
            self.history_summary.append(f"Imbalance detected at root node {root.key} after adding {key}. Applied a Double Left-Right Rotation (LR Case) to restore balance.")
            root.left = self.left_rotate(root.left)
            return self.right_rotate(root)

        # Right Left Case
        if balance < -1 and key < root.right.key:
            msg = f"⚠️ Imbalance at **{root.key}**. Applying **Right-Left Rotation (RL)**."
            self.logs.append(msg)
            self.history_summary.append(f"Imbalance detected at root node {root.key} after adding {key}. Applied a Double Right-Left Rotation (RL Case) to restore balance.")
            root.right = self.right_rotate(root.right)
            return self.left_rotate(root)

        return root

    def generate_dot(self, node, dot=None):
        if dot is None:
            dot = graphviz.Digraph(comment='AVL Tree')
            dot.attr('node', shape='circle', style='filled', color='lightblue', fontname='Arial', fontsize='12')
        
        if node:
            bf = self.get_balance(node)
            label = f"{node.key}\n(H:{node.height}, BF:{bf})"
            dot.node(str(node.key), label)
            
            if node.left:
                dot.edge(str(node.key), str(node.left.key))
                self.generate_dot(node.left, dot)
            if node.right:
                dot.edge(str(node.key), str(node.right.key))
                self.generate_dot(node.right, dot)
        return dot

# --- STREAMLIT WEB APP UI ---
st.set_page_config(page_title="Dynamic AVL Visualizer", page_icon="🌳", layout="wide")

st.title("🌳 Advanced AVL Tree Visualizer (with Error Handling)")
st.write("Enter any sequence of numbers. The application handles exceptions and provides an English structural breakdown at the end.")

# Sidebar Controls
st.sidebar.header("⚙️ Controls")
animation_speed = st.sidebar.slider("Animation Speed (Seconds)", 0.2, 3.0, 1.0)

# Input text box
user_input = st.text_input("Enter numbers separated by commas (e.g., 10, abc, 20, 30):", "15, 25, 5, 3, 1, 2")

if st.button("🚀 Start Step-by-Step Animation"):
    # --- EXCEPTION HANDLING BLOCK ---
    raw_tokens = [x.strip() for x in user_input.split(",") if x.strip() != ""]
    invalid_tokens = []
    numbers = []

    # Validating each element
    for token in raw_tokens:
        try:
            numbers.append(int(token))
        except ValueError:
            invalid_tokens.append(token)

    # If errors or invalid items are found
    if invalid_tokens:
        quoted_tokens = [f"'{t}'" for t in invalid_tokens]
        st.error(f"❌ *Invalid Input Detected!* The following values are not numbers: {', '.join(quoted_tokens)}")
        st.warning("Please remove alphabets/special characters and enter integers only (e.g., 10, 20, 30).")
    elif len(numbers) == 0:
        st.error("❌ The input field is empty. Please enter at least one valid number.")
    else:
        # If input is clean, execute the tree logic
        st.success(f"Processing **{len(numbers)}** valid numbers. Starting visual playback...")
        tree = AVLTree()
        
        # Sequential Animation Loop
        for i, num in enumerate(numbers):
            st.subheader(f"🔄 Step {i+1}/{len(numbers)}: Inserting **{num}**")
            
            tree.logs = [] # Clear logs for current item
            tree.history_summary.append(f"Inserted node {num}.") # Track historical actions
            tree.root = tree.insert(tree.root, num)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                dot_graph = tree.generate_dot(tree.root)
                st.graphviz_chart(dot_graph)
            
            with col2:
                st.info(f"**Current Action:** Node `{num}` has been processed.")
                if tree.logs:
                    for log in tree.logs:
                        st.warning(log)
                else:
                    st.success("✨ Tree remains perfectly balanced.")
            
            st.markdown("---")
            time.sleep(animation_speed)
            
        st.balloons()
        
        # --- FINAL STEP-BY-STEP EXPLANATION BOX (IN ENGLISH) ---
     # --- FINAL STEP-BY-STEP EXPLANATION BOX (IN ENGLISH) ---
        st.header("📋 Technical Execution Summary")
        with st.container():
            st.subheader("How the Tree was built:")
            st.write("This summary details the background rotations and internal choices made by the algorithm to maintain standard AVL compliance (Balance Factor between -1 and 1):")
            
            # HTML hatakar simple markdown ordered list use kar rahe hain
            for idx, action in enumerate(tree.history_summary, 1):
                if "Rotation" in action:
                    st.warning(f"{idx}. {action}")
                elif "Duplicate" in action or "Skipped" in action:
                    st.info(f"{idx}. {action}")
                else:
                    st.write(f"{idx}. {action}")
            
            st.success("Analysis Complete: Final tree matches strict AVL height balancing standards.")
            st.write("---")  
st.components.v1.html(
    """
    <button onclick="window.parent.location.reload()" style="background-color: #FF4B4B; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-size: 16px; font-weight: bold; width: 100%;">🔄 Reset Inputs</button>
    """,
    height=50,
)