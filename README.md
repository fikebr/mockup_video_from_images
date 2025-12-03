# Mockup Video from Images

A CLI application that creates mockup videos from images with motion effects and transitions. Perfect for creating engaging social media content, product showcases, or visual presentations.

## Features

- **Motion Effects**: Add subtle motion to images (pan, zoom, bounce)
- **Transitions**: Smooth transitions between images (fade, slide)
- **Flexible Configuration**: Customize duration, resolution, motion types, and more
- **Automatic Optimization**: Optimized for file size while maintaining quality
- **EXIF Support**: Automatically handles image orientation

## Requirements

- Python 3.14+
- FFmpeg (required by MoviePy)

## Installation

1. Install dependencies using `uv`:
   ```bash
   uv sync
   ```

2. The `mockup-video` command will be available after installation.

### Windows Batch Script (Optional)

For Windows users, a convenient batch script is provided in the `scripts` folder:

1. Add the `scripts` folder to your system PATH, or copy `scripts/mockups.bat` to a directory already in your PATH.

2. Navigate to any folder containing images and run:
   ```batch
   mockups jpg
   ```

   This will:
   - Find all `.jpg` files in the current directory
   - Automatically change to the project directory
   - Run the mockup video generator with all found images
   - Output the video in the same directory as the first image

   You can use any image extension:
   ```batch
   mockups png
   mockups jpeg
   mockups webp
   ```

## Usage

### Basic Usage

Create a video from multiple images with default settings:
```bash
uv run mockup-video image1.jpg image2.jpg image3.jpg
```

The output video will be saved as `image1.mp4` (same directory as the first image).

### Specify Output File

```bash
uv run mockup-video image1.jpg image2.jpg --output my_video.mp4
```

### Custom Duration

```bash
uv run mockup-video image1.jpg image2.jpg --duration 12
```

Duration must be between 5-15 seconds (default: 10 seconds). The time is evenly distributed across all images.

### Custom Motion Types

Use random motions (default):
```bash
uv run mockup-video image1.jpg image2.jpg image3.jpg
```

Specify motions for each image:
```bash
uv run mockup-video image1.jpg image2.jpg image3.jpg --motion pan,zoom,bounce
```

Available motion types:
- `pan` - Horizontal or vertical panning
- `zoom` - Zoom in or zoom out
- `bounce` - Subtle vertical bounce animation

### Custom Resolution

Default is 1080×1350 (4:5 aspect ratio). Change it:
```bash
uv run mockup-video image1.jpg image2.jpg --size 1920x1080
```

### Transition Types

- `fade` - Crossfade between images (default)
- `slide` - Slide transition in random directions
- `none` - No transitions

```bash
uv run mockup-video image1.jpg image2.jpg --transition slide
```

### Advanced Options

```bash
uv run mockup-video image1.jpg image2.jpg \
  --duration 10 \
  --size 1080x1350 \
  --motion random \
  --transition fade \
  --fps 30 \
  --codec libx264 \
  --crf 23 \
  --preset medium
```

## Command-Line Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `images` | - | Required | One or more input image paths |
| `--output` | `-o` | Auto | Output video path (default: first image name with .mp4) |
| `--duration` | `-d` | 10.0 | Total video duration in seconds (5-15) |
| `--size` | - | 1080x1350 | Video resolution WxH |
| `--motion` | - | random | Motion types: comma-separated list or 'random' |
| `--fps` | - | 30 | Frames per second |
| `--transition` | - | fade | Transition type: fade, slide, or none |
| `--codec` | - | libx264 | FFmpeg codec |
| `--crf` | - | 23 | FFmpeg CRF quality (lower = better quality) |
| `--preset` | - | medium | FFmpeg preset |

## Output Specifications

- **Format**: MP4
- **Resolution**: 1080p (default: 1080×1350 for 4:5 aspect ratio)
- **Duration**: 5-15 seconds
- **Audio**: None
- **File Size**: Optimized to stay under 100 MB

## Examples

### Using the Windows Batch Script

Navigate to a folder with images and run:
```batch
mockups jpg
```

This automatically finds all `.jpg` files in the current directory and generates a video.

### Social Media Square Video
```bash
uv run mockup-video photo1.jpg photo2.jpg photo3.jpg --size 1080x1080 --duration 15
```

### Product Showcase with Pan Motion
```bash
uv run mockup-video product1.jpg product2.jpg --motion pan,pan --transition fade
```

### Quick Preview with No Transitions
```bash
uv run mockup-video img1.jpg img2.jpg img3.jpg --transition none --duration 5
```

## Logging

The application logs to both console and `mockup_video.log` file. Check the log file for detailed processing information and any errors.

## License

See LICENSE file for details.



