import matplotlib.pyplot as plt
from PIL import Image

# Path to the body images files
male_image_path = 'jbi100_app/assets/male_body_map.jpg'
female_image_path = 'jbi100_app/assets/female_body_map.png'

# Open the image and convert it to RGB format (no transparency).
male_body_image = Image.open(male_image_path).convert("RGB")

female_body_image = Image.open(female_image_path).convert("RGB")

# Get the dimensions of the image (width and height in pixels).
m_width, m_height = female_body_image.size
f_width, f_height = female_body_image.size

fig, ax = plt.subplots(figsize=(8, 12))  # Set the figure size to suit the image dimensions.

# Set the background color for the axes.
ax.set_facecolor('white')

# Display the image on the axes.
ax.imshow(male_body_image)

# Add a coordinate grid.
ax.set_xticks(range(0, m_width, 15))  # X-axis grid lines every 15 pixels.
ax.set_yticks(range(0, m_height, 15))  # Y-axis grid lines every 15 pixels.
ax.grid(True, linestyle='--', alpha=0.5)  # Add grid with dashed lines and semi-transparency.

# Define a callback function to handle mouse click events.
def on_click(event):
    # Print the X and Y coordinates of the click location in the console.
    if event.xdata is not None and event.ydata is not None:  # Ensure valid coordinates.
        print(f"({event.xdata:.0f}, {event.ydata:.0f})")

# Connect the click event to the callback function.
cid = fig.canvas.mpl_connect('button_press_event', on_click)

plt.show()