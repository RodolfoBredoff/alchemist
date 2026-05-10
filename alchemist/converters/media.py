"""
Media converter for video and audio formats using FFmpeg.
"""

import subprocess
from pathlib import Path
from typing import Optional
from rich.progress import Progress, TaskID

from .base import BaseConverter, ConversionError
from ..utils import check_external_tool, get_temp_file, cleanup_temp_file

try:
    import ffmpeg
    HAS_FFMPEG_PYTHON = True
except ImportError:
    HAS_FFMPEG_PYTHON = False


class MediaConverter(BaseConverter):
    """
    Converter for media formats: video <-> audio.
    Requires FFmpeg to be installed.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "MediaConverter"
        self.description = "Converts between video and audio formats"
        
        self.has_ffmpeg, _ = check_external_tool('ffmpeg')
        
        self.video_formats = ['mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv', 'mpeg', 'mpg']
        self.audio_formats = ['mp3', 'wav', 'aac', 'ogg', 'flac', 'm4a']
        
        self.supported_inputs = self.video_formats + self.audio_formats
        self.supported_outputs = self.video_formats + self.audio_formats
    
    def can_convert(self, from_format: str, to_format: str) -> bool:
        """Check if conversion is supported."""
        from_fmt = from_format.lower()
        to_fmt = to_format.lower()
        
        if from_fmt == to_fmt:
            return False
        
        if not self.has_ffmpeg:
            return False
        
        if from_fmt not in self.supported_inputs:
            return False
        if to_fmt not in self.supported_outputs:
            return False
        
        return True
    
    def convert(
        self,
        input_path: Path,
        output_path: Path,
        progress: Optional[Progress] = None,
        task_id: Optional[TaskID] = None,
        **options
    ) -> Path:
        """Convert media file from one format to another."""
        if not self.has_ffmpeg:
            raise ConversionError("FFmpeg is required for media conversion. Please install FFmpeg.")
        
        from_format = input_path.suffix.lower().lstrip('.')
        to_format = output_path.suffix.lower().lstrip('.')
        
        self.validate_input(input_path, from_format)
        self.prepare_output_path(output_path)
        
        self.update_progress(progress, task_id, description=f"Converting {from_format} to {to_format}...")
        
        try:
            is_from_video = from_format in self.video_formats
            is_to_video = to_format in self.video_formats
            is_from_audio = from_format in self.audio_formats
            is_to_audio = to_format in self.audio_formats
            
            if is_from_video and is_to_audio:
                return self._video_to_audio(input_path, output_path, to_format, progress, task_id, **options)
            elif is_from_audio and is_to_video:
                return self._audio_to_video(input_path, output_path, to_format, progress, task_id, **options)
            elif is_from_video and is_to_video:
                return self._video_to_video(input_path, output_path, to_format, progress, task_id, **options)
            elif is_from_audio and is_to_audio:
                return self._audio_to_audio(input_path, output_path, to_format, progress, task_id, **options)
            else:
                raise ConversionError(f"Unsupported conversion: {from_format} to {to_format}")
        
        except Exception as e:
            if isinstance(e, ConversionError):
                raise
            raise ConversionError(f"Media conversion failed: {str(e)}")
    
    def _video_to_audio(
        self,
        input_path: Path,
        output_path: Path,
        audio_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID],
        **options
    ) -> Path:
        """Extract audio from video file."""
        quality = options.get('quality', '192k')
        
        cmd = [
            'ffmpeg',
            '-i', str(input_path),
            '-vn',
            '-acodec', self._get_audio_codec(audio_format),
            '-b:a', quality,
            str(output_path),
            '-y'
        ]
        
        self._run_ffmpeg(cmd, progress, task_id)
        return output_path
    
    def _audio_to_video(
        self,
        input_path: Path,
        output_path: Path,
        video_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID],
        **options
    ) -> Path:
        """Create video from audio with static image."""
        image_path = options.get('image_path')
        
        if image_path and Path(image_path).exists():
            static_image = Path(image_path)
        else:
            static_image = self._create_default_image()
        
        try:
            cmd = [
                'ffmpeg',
                '-loop', '1',
                '-i', str(static_image),
                '-i', str(input_path),
                '-c:v', 'libx264',
                '-tune', 'stillimage',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-pix_fmt', 'yuv420p',
                '-shortest',
                str(output_path),
                '-y'
            ]
            
            self._run_ffmpeg(cmd, progress, task_id)
            return output_path
        
        finally:
            if not options.get('image_path'):
                cleanup_temp_file(static_image)
    
    def _video_to_video(
        self,
        input_path: Path,
        output_path: Path,
        video_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID],
        **options
    ) -> Path:
        """Convert video format."""
        quality = options.get('quality', 'medium')
        
        crf_values = {
            'high': '18',
            'medium': '23',
            'low': '28'
        }
        crf = crf_values.get(quality, '23')
        
        cmd = [
            'ffmpeg',
            '-i', str(input_path),
            '-c:v', 'libx264',
            '-crf', crf,
            '-c:a', 'aac',
            '-b:a', '192k',
            str(output_path),
            '-y'
        ]
        
        self._run_ffmpeg(cmd, progress, task_id)
        return output_path
    
    def _audio_to_audio(
        self,
        input_path: Path,
        output_path: Path,
        audio_format: str,
        progress: Optional[Progress],
        task_id: Optional[TaskID],
        **options
    ) -> Path:
        """Convert audio format."""
        quality = options.get('quality', '192k')
        
        cmd = [
            'ffmpeg',
            '-i', str(input_path),
            '-acodec', self._get_audio_codec(audio_format),
            '-b:a', quality,
            str(output_path),
            '-y'
        ]
        
        self._run_ffmpeg(cmd, progress, task_id)
        return output_path
    
    def _get_audio_codec(self, audio_format: str) -> str:
        """Get appropriate audio codec for format."""
        codecs = {
            'mp3': 'libmp3lame',
            'aac': 'aac',
            'ogg': 'libvorbis',
            'wav': 'pcm_s16le',
            'flac': 'flac',
            'm4a': 'aac',
        }
        return codecs.get(audio_format.lower(), 'copy')
    
    def _run_ffmpeg(
        self,
        cmd: list,
        progress: Optional[Progress],
        task_id: Optional[TaskID]
    ):
        """Run FFmpeg command with error handling."""
        try:
            self.update_progress(progress, task_id, advance=10)
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            if result.returncode != 0:
                error_msg = result.stderr if result.stderr else "Unknown FFmpeg error"
                raise ConversionError(f"FFmpeg failed: {error_msg}")
            
            self.update_progress(progress, task_id, advance=80)
        
        except subprocess.TimeoutExpired:
            raise ConversionError("FFmpeg conversion timed out (10 minutes limit)")
        except FileNotFoundError:
            raise ConversionError("FFmpeg not found. Please install FFmpeg.")
    
    def _create_default_image(self) -> Path:
        """Create a default static image for audio-to-video conversion."""
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            img = Image.new('RGB', (1280, 720), color=(30, 30, 40))
            draw = ImageDraw.Draw(img)
            
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 60)
            except:
                font = ImageFont.load_default()
            
            text = "Audio Track"
            
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            position = ((1280 - text_width) // 2, (720 - text_height) // 2)
            draw.text(position, text, fill=(200, 200, 200), font=font)
            
            temp_image = get_temp_file('.png')
            img.save(temp_image)
            
            return temp_image
        
        except ImportError:
            black_image = get_temp_file('.png')
            cmd = [
                'ffmpeg',
                '-f', 'lavfi',
                '-i', 'color=c=black:s=1280x720:d=1',
                '-frames:v', '1',
                str(black_image),
                '-y'
            ]
            subprocess.run(cmd, capture_output=True, timeout=10)
            return black_image
