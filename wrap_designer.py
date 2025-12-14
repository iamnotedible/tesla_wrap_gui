"""
Cybertruck Wrap Designer
A GUI application for designing vehicle wraps by overlaying images onto a template.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import os


class DraggableImage:
    """Represents an image that can be dragged around the canvas."""
    
    def __init__(self, image_path, canvas, x=100, y=100, initial_scale=1.0, max_width=None, max_height=None):
        loaded_image = Image.open(image_path).convert("RGBA")
        
        # Resize the original image if it exceeds max dimensions
        if max_width and max_height:
            if loaded_image.width > max_width or loaded_image.height > max_height:
                # Calculate scale to fit within max dimensions (maintain aspect ratio)
                scale_x = max_width / loaded_image.width
                scale_y = max_height / loaded_image.height
                fit_scale = min(scale_x, scale_y)
                new_width = int(loaded_image.width * fit_scale)
                new_height = int(loaded_image.height * fit_scale)
                loaded_image = loaded_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        self.original_image = loaded_image
        self.canvas = canvas
        self.x = x
        self.y = y
        self.scale = 1.0
        self.rotation = 0  # Rotation angle in degrees
        self.canvas_image = None
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.corner_dragging = None  # Track which corner is being dragged
        self.drag_start_scale = 1.0
        self.drag_start_width = 0
        self.drag_start_height = 0
        
    def resize(self, scale):
        """Resize the image by a scale factor."""
        self.scale = scale
        
    def get_image(self):
        """Get the scaled and rotated image."""
        width = int(self.original_image.width * self.scale)
        height = int(self.original_image.height * self.scale)
        scaled = self.original_image.resize((width, height), Image.Resampling.LANCZOS)
        if self.rotation != 0:
            return scaled.rotate(self.rotation, expand=True, resample=Image.Resampling.BICUBIC)
        return scaled
    
    def get_corner_handle(self, canvas_x, canvas_y, handle_size=10):
        """Check if click is on a corner handle. Returns corner name or None."""
        scaled_img = self.get_image()
        w, h = scaled_img.size
        
        corners = {
            'bottom_right': (self.x + w, self.y + h),
            'bottom_left': (self.x, self.y + h),
            'top_right': (self.x + w, self.y),
            'top_left': (self.x, self.y)
        }
        
        for corner_name, (cx, cy) in corners.items():
            if abs(canvas_x - cx) <= handle_size and abs(canvas_y - cy) <= handle_size:
                return corner_name
        return None


class WrapDesigner:
    """Main application for designing vehicle wraps."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Cybertruck Wrap Designer")
        
        # Set default template path
        self.template_path = "template.png"
        self.template_image = None
        self.white_mask = None
        self.loaded_images = []
        self.selected_image = None
        
        # Create UI
        self.create_ui()
        
        # Load template
        self.load_template()
        
    def create_ui(self):
        """Create the user interface."""
        # Control frame
        control_frame = tk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        tk.Button(control_frame, text="Load Template", command=self.load_template_dialog).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Add Image", command=self.add_image).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Move Forward", command=self.move_forward).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Move Backward", command=self.move_backward).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Save Result", command=self.save_result).pack(side=tk.LEFT, padx=2)
        
        # Scale controls
        tk.Label(control_frame, text="Scale:").pack(side=tk.LEFT, padx=(20, 2))
        self.scale_var = tk.DoubleVar(value=1.0)
        scale_slider = tk.Scale(control_frame, from_=0.1, to=3.0, resolution=0.01, 
                               orient=tk.HORIZONTAL, variable=self.scale_var, 
                               command=self.update_scale, length=200)
        scale_slider.pack(side=tk.LEFT, padx=2)
        
        # Rotation controls
        tk.Label(control_frame, text="Rotation:").pack(side=tk.LEFT, padx=(20, 2))
        self.rotation_var = tk.DoubleVar(value=0)
        rotation_slider = tk.Scale(control_frame, from_=0, to=360, resolution=1, 
                                  orient=tk.HORIZONTAL, variable=self.rotation_var, 
                                  command=self.update_rotation, length=200)
        rotation_slider.pack(side=tk.LEFT, padx=2)
        
        # Canvas
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add scrollbars
        h_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        v_scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas = tk.Canvas(canvas_frame, bg='gray', 
                               xscrollcommand=h_scrollbar.set, 
                               yscrollcommand=v_scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        h_scrollbar.config(command=self.canvas.xview)
        v_scrollbar.config(command=self.canvas.yview)
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        
    def load_template(self):
        """Load the wrap template."""
        if os.path.exists(self.template_path):
            try:
                self.template_image = Image.open(self.template_path).convert("RGBA")
                self.create_white_mask()
                # Set window size to match template
                self.root.geometry(f"{self.template_image.width}x{self.template_image.height + 50}")
                self.update_canvas()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load template: {e}")
        else:
            messagebox.showwarning("Template Not Found", 
                                  f"Template file '{self.template_path}' not found.\nPlease load a template.")
    
    def load_template_dialog(self):
        """Open dialog to load a new template."""
        filepath = filedialog.askopenfilename(
            title="Select Wrap Template",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if filepath:
            self.template_path = filepath
            self.load_template()
    
    def create_white_mask(self):
        """Create a mask for the white regions of the template."""
        if self.template_image is None:
            return
            
        # Convert to RGB for color comparison
        rgb_image = self.template_image.convert("RGB")
        
        # Create a mask where white pixels are True
        self.white_mask = Image.new("L", rgb_image.size, 0)
        pixels = rgb_image.load()
        mask_pixels = self.white_mask.load()
        
        # Consider pixels as "white" if they're close to white (to handle antialiasing)
        white_threshold = 240
        for y in range(rgb_image.height):
            for x in range(rgb_image.width):
                r, g, b = pixels[x, y]
                if r > white_threshold and g > white_threshold and b > white_threshold:
                    mask_pixels[x, y] = 255
    
    def add_image(self):
        """Add a new image to the canvas."""
        filepath = filedialog.askopenfilename(
            title="Select Image to Add",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"), ("All files", "*.*")]
        )
        if filepath:
            try:
                # Pass template dimensions to auto-resize large images
                max_width = self.template_image.width if self.template_image else None
                max_height = self.template_image.height if self.template_image else None
                
                img = DraggableImage(filepath, self.canvas, max_width=max_width, max_height=max_height)
                self.loaded_images.append(img)
                self.selected_image = img
                self.scale_var.set(1.0)
                self.rotation_var.set(0)
                self.update_canvas()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")
    
    def remove_selected(self):
        """Remove the selected image."""
        if self.selected_image and self.selected_image in self.loaded_images:
            self.loaded_images.remove(self.selected_image)
            self.selected_image = None
            self.update_canvas()
    
    def move_forward(self):
        """Move the selected image one layer forward (higher in render order)."""
        if self.selected_image and self.selected_image in self.loaded_images:
            idx = self.loaded_images.index(self.selected_image)
            if idx < len(self.loaded_images) - 1:
                # Swap with next item
                self.loaded_images[idx], self.loaded_images[idx + 1] = self.loaded_images[idx + 1], self.loaded_images[idx]
                self.update_canvas()
    
    def move_backward(self):
        """Move the selected image one layer backward (lower in render order)."""
        if self.selected_image and self.selected_image in self.loaded_images:
            idx = self.loaded_images.index(self.selected_image)
            if idx > 0:
                # Swap with previous item
                self.loaded_images[idx], self.loaded_images[idx - 1] = self.loaded_images[idx - 1], self.loaded_images[idx]
                self.update_canvas()
    
    def update_scale(self, value):
        """Update the scale of the selected image."""
        if self.selected_image:
            self.selected_image.resize(float(value))
            self.update_canvas()
    
    def update_rotation(self, value):
        """Update the rotation of the selected image."""
        if self.selected_image:
            self.selected_image.rotation = float(value)
            self.update_canvas()
    
    def update_canvas(self):
        """Redraw the entire canvas."""
        if self.template_image is None:
            return
            
        # Create composite image
        composite = self.template_image.copy()
        
        # Process each loaded image
        for img_obj in self.loaded_images:
            scaled_img = img_obj.get_image()
            
            # Create a version of the image masked to only show in white areas
            masked_img = self.apply_white_mask(scaled_img, img_obj.x, img_obj.y)
            
            # Paste the masked image onto composite
            if masked_img:
                composite.paste(masked_img, (img_obj.x, img_obj.y), masked_img)
        
        # Highlight selected image with corner handles
        if self.selected_image:
            draw = ImageDraw.Draw(composite)
            x, y = self.selected_image.x, self.selected_image.y
            scaled_img = self.selected_image.get_image()
            w, h = scaled_img.size
            draw.rectangle([x-2, y-2, x+w+2, y+h+2], outline="red", width=3)
            
            # Draw corner handles
            handle_size = 8
            corners = [(x, y), (x+w, y), (x, y+h), (x+w, y+h)]
            for cx, cy in corners:
                draw.rectangle([cx-handle_size, cy-handle_size, cx+handle_size, cy+handle_size], 
                             fill="blue", outline="white", width=2)
        
        # Update canvas
        self.canvas_image = ImageTk.PhotoImage(composite)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.canvas_image)
        self.canvas.config(scrollregion=(0, 0, composite.width, composite.height))
    
    def apply_white_mask(self, image, x, y):
        """Apply the white mask to an image at a given position."""
        if self.white_mask is None:
            return image
        
        # Create a new transparent image the same size as the input
        result = Image.new("RGBA", image.size, (0, 0, 0, 0))
        
        # For each pixel in the image, check if it overlaps with white area
        for img_y in range(image.height):
            for img_x in range(image.width):
                # Calculate position in template
                template_x = x + img_x
                template_y = y + img_y
                
                # Check if within template bounds and on white area
                if (0 <= template_x < self.white_mask.width and 
                    0 <= template_y < self.white_mask.height):
                    if self.white_mask.getpixel((template_x, template_y)) > 0:
                        result.putpixel((img_x, img_y), image.getpixel((img_x, img_y)))
        
        return result
    
    def on_mouse_down(self, event):
        """Handle mouse button press."""
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # First check if clicking on selected image's corner handle
        if self.selected_image:
            corner = self.selected_image.get_corner_handle(canvas_x, canvas_y)
            if corner:
                self.selected_image.corner_dragging = corner
                self.selected_image.drag_start_x = canvas_x
                self.selected_image.drag_start_y = canvas_y
                self.selected_image.drag_start_scale = self.selected_image.scale
                scaled_img = self.selected_image.get_image()
                self.selected_image.drag_start_width = scaled_img.width
                self.selected_image.drag_start_height = scaled_img.height
                return
        
        # Check if clicking on an existing image (in reverse order to get top-most)
        for img_obj in reversed(self.loaded_images):
            scaled_img = img_obj.get_image()
            if (img_obj.x <= canvas_x <= img_obj.x + scaled_img.width and
                img_obj.y <= canvas_y <= img_obj.y + scaled_img.height):
                self.selected_image = img_obj
                self.scale_var.set(img_obj.scale)
                self.rotation_var.set(img_obj.rotation)
                img_obj.dragging = True
                img_obj.drag_start_x = canvas_x - img_obj.x
                img_obj.drag_start_y = canvas_y - img_obj.y
                self.update_canvas()
                return
    
    def on_mouse_drag(self, event):
        """Handle mouse drag."""
        if not self.selected_image:
            return
            
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Handle corner resizing
        if self.selected_image.corner_dragging:
            dx = canvas_x - self.selected_image.drag_start_x
            dy = canvas_y - self.selected_image.drag_start_y
            
            corner = self.selected_image.corner_dragging
            
            # Calculate new dimensions based on corner being dragged
            if corner == 'bottom_right':
                new_width = max(20, self.selected_image.drag_start_width + dx)
                new_height = max(20, self.selected_image.drag_start_height + dy)
            elif corner == 'bottom_left':
                new_width = max(20, self.selected_image.drag_start_width - dx)
                new_height = max(20, self.selected_image.drag_start_height + dy)
                if new_width != self.selected_image.drag_start_width:
                    self.selected_image.x = int(self.selected_image.x + (self.selected_image.drag_start_width - new_width))
            elif corner == 'top_right':
                new_width = max(20, self.selected_image.drag_start_width + dx)
                new_height = max(20, self.selected_image.drag_start_height - dy)
                if new_height != self.selected_image.drag_start_height:
                    self.selected_image.y = int(self.selected_image.y + (self.selected_image.drag_start_height - new_height))
            elif corner == 'top_left':
                new_width = max(20, self.selected_image.drag_start_width - dx)
                new_height = max(20, self.selected_image.drag_start_height - dy)
                if new_width != self.selected_image.drag_start_width:
                    self.selected_image.x = int(self.selected_image.x + (self.selected_image.drag_start_width - new_width))
                if new_height != self.selected_image.drag_start_height:
                    self.selected_image.y = int(self.selected_image.y + (self.selected_image.drag_start_height - new_height))
            
            # Calculate and apply new scale (use average of width and height ratios)
            scale_x = new_width / self.selected_image.original_image.width
            scale_y = new_height / self.selected_image.original_image.height
            new_scale = (scale_x + scale_y) / 2
            self.selected_image.scale = max(0.1, min(10.0, new_scale))
            self.scale_var.set(self.selected_image.scale)
            self.update_canvas()
            
        # Handle position dragging
        elif self.selected_image.dragging:
            self.selected_image.x = int(canvas_x - self.selected_image.drag_start_x)
            self.selected_image.y = int(canvas_y - self.selected_image.drag_start_y)
            self.update_canvas()
    
    def on_mouse_up(self, event):
        """Handle mouse button release."""
        if self.selected_image:
            self.selected_image.dragging = False
            self.selected_image.corner_dragging = None
    
    def save_result(self):
        """Save the final composite image."""
        if self.template_image is None:
            messagebox.showwarning("No Template", "Please load a template first.")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Save Wrap Design",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        
        if filepath:
            try:
                # Create final composite (without selection highlight)
                composite = self.template_image.copy()
                
                for img_obj in self.loaded_images:
                    scaled_img = img_obj.get_image()
                    masked_img = self.apply_white_mask(scaled_img, img_obj.x, img_obj.y)
                    if masked_img:
                        composite.paste(masked_img, (img_obj.x, img_obj.y), masked_img)
                
                composite.save(filepath)
                messagebox.showinfo("Success", f"Saved to {filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")


def main():
    root = tk.Tk()
    app = WrapDesigner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
