# Cybertruck Wrap Designer

A Python GUI application for designing vehicle wraps by overlaying images onto a template.

This tool is designed to work with Tesla's custom wrap templates from [Tesla Custom Wraps repository](https://github.com/teslamotors/custom-wraps). Download templates for Cybertruck, Model 3, Model Y, and other Tesla vehicles.

## Features

- **Template Management**: Load wrap template images (default: template.png)
- **Image Overlay**: Add multiple images to the template with support for PNG, JPG, JPEG, BMP, and GIF formats
- **Drag & Drop**: Click and drag images to position them anywhere on the canvas
- **Interactive Resizing**: Drag corner handles to resize images interactively
- **Scale Control**: Fine-tune image size with a precision slider (0.01 resolution)
- **Rotation**: Rotate images 0-360 degrees using a slider
- **Layer Management**: Move images forward or backward in the rendering order
- **Smart Auto-Resize**: Large images automatically resize to fit template dimensions while maintaining aspect ratio
- **Intelligent Masking**: Only portions overlapping white regions of the template are visible
- **Export**: Save the final design as a high-quality PNG

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python wrap_designer.py
```

2. The app will automatically load `template.png` if it exists in the same directory
3. The window size automatically adjusts to match your template dimensions
4. Click "Add Image" to load images you want to overlay (images larger than the template will be auto-resized)
5. Click and drag images to position them on the template
6. Use corner handles (blue squares) to resize images by dragging
7. Adjust the scale and rotation sliders for fine control
8. Use "Move Forward" / "Move Backward" to adjust layer order
9. Click "Save Result" to export your design

## Controls

### Buttons
- **Load Template**: Load a different wrap template image
- **Add Image**: Add a new image to overlay (supports PNG, JPG, JPEG, BMP, GIF)
- **Remove Selected**: Delete the currently selected image
- **Move Forward**: Move selected image one layer up (renders on top)
- **Move Backward**: Move selected image one layer down (renders behind)
- **Save Result**: Export the final design as PNG

### Sliders
- **Scale**: Resize the selected image (0.1x to 3.0x, with 0.01 precision)
- **Rotation**: Rotate the selected image (0-360 degrees)

### Mouse Controls
- **Click on image**: Select an image (shows red border and blue corner handles)
- **Drag image**: Move the selected image to a new position
- **Drag corner handles**: Resize the image interactively while maintaining aspect ratio

## Notes

- Only portions of overlay images that fall within white regions of the template will be visible
- Images larger than the template are automatically resized to fit while maintaining aspect ratio
- Click on an image to select it before scaling, rotating, or removing
- The selected image is highlighted with a red border and blue corner handles
- Layer order determines which images appear on top (use Move Forward/Backward to adjust)

## Template Source

Wrap templates are provided by Tesla Motors and available at:
[https://github.com/teslamotors/custom-wraps](https://github.com/teslamotors/custom-wraps)

Download the appropriate template for your vehicle model (Cybertruck, Model 3, Model Y, etc.)
- The scale slider starts at 1.0 even for auto-resized images
- All transformations are non-destructive and can be adjusted at any time before saving
