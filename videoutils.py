import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont


class SubtitleRenderer:
    def __init__(
        self,
        frame_size: tuple[int, int],
        font_path="font.ttf",  # Path to a TTF font that supports Farsi
        font_size=32,
        color=(255, 255, 255),
        stroke_color=(0, 0, 0),  # Stroke color (black)
        stroke_thickness=2,  # Stroke thickness
        margin=30,
    ):
        self.font = ImageFont.truetype(font_path, font_size)
        self.color = color
        self.frame_width = frame_size[0]
        self.frame_height = frame_size[1]
        self.stroke_color = stroke_color
        self.stroke_thickness = stroke_thickness
        self.margin = margin
        self.cached_image = None  # Cache for the rendered image
        self.cached_text = ""  # Last rendered text to compare changes
        self.font_size = font_size  # Store font size for height calculations
        # self.cached_text: str = ""
        # self.cached_image: np.ndarray | None = None

    # def update(self, text: str) -> None:
    #     """Call this whenever you have new subtitle text."""
    #     if text != self.cached_text:
    #         self.cached_text = text
    #         if text:
    #             self.cached_image = self.render_text(text)
    #         else:
    #             self.cached_image = None

    def render_text(self, text):
        """Renders multi-line text as a small image with stroke."""
        max_text_width = self.frame_width - self.margin * 2

        lines = []
        words = text.split(" ")
        current_line = ""

        for word in words:
            # Check width for the current line with the new word added
            test_line = f"{current_line} {word}".strip()
            text_bbox = self.font.getbbox(test_line)  # Get bounding box of the text
            text_width = text_bbox[2] - text_bbox[0]  # Calculate width from bbox

            if text_width <= max_text_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word

        # Add the last line
        if current_line:
            lines.append(current_line)

        # Calculate the total height for the final image
        total_height = (
            sum(
                self.font.getbbox(line)[3] - self.font.getbbox(line)[1]
                for line in lines
            )
            + self.margin * 2
        )
        text_image = Image.new(
            "RGBA", (max_text_width, int(total_height)), (0, 0, 0, 0)
        )
        draw = ImageDraw.Draw(text_image)

        y = self.margin
        for line in lines:
            # Calculate the width of the line for center alignment
            line_bbox = self.font.getbbox(line)
            line_width = line_bbox[2] - line_bbox[0]
            x = (max_text_width - line_width) // 2  # Center align x-coordinate

            # Draw stroke
            draw.text(
                (x, y),
                line,
                font=self.font,
                fill="black",
                stroke_width=self.stroke_thickness,
            )
            # Draw text
            draw.text((x, y), line, font=self.font, fill="white")
            y += line_bbox[3] - line_bbox[1]  # Increment y based on line height

        return np.array(text_image)

    def process_frame(self, frame, text):
        """Renders the text if it has changed; otherwise, uses the cached image."""
        # Check if the text has changed
        # st = time.perf_counter_ns()
        if text != self.cached_text:
            # print("PERF: new text render cache miss")
            self.cached_text = text
            self.cached_image = self.render_text(text)

        if self.cached_image is not None:
            frame = Image.fromarray(frame)
            text_overlay = Image.fromarray(self.cached_image)

            text_height = self.cached_image.shape[0]
            overlay_y = self.frame_height - text_height - self.margin

            overlay_x = (self.frame_width - text_overlay.width) // 2

            frame.paste(text_overlay, (overlay_x, overlay_y), text_overlay)

        # et = time.perf_counter_ns()
        # print(int((et - st) / (1000 * 1000)))
        return np.array(frame)
