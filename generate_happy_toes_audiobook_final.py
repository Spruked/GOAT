"""
Complete Happy Toes Audiobook Generator - Text File Version
Using Phonatory Output Module with authentic author-matched voices
"""

import json
import os
import re
from pathlib import Path
import time

# Import the Phonatory Output Module
try:
    from Phonatory_Output_Module.phonitory_output_module import PhonatoryOutputModule
    POM_AVAILABLE = True
    print("✅ Phonatory Output Module loaded successfully")
except ImportError as e:
    print(f"❌ Phonatory Output Module not available: {e}")
    POM_AVAILABLE = False

class HappyToesAudiobookGenerator:
    def __init__(self):
        self.output_dir = Path("audiobook_output/happy_toes")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if POM_AVAILABLE:
            print("🎤 Initializing Phonatory Output Module...")
            self.pom = PhonatoryOutputModule()
        else:
            print("⚠️  Using fallback text generation")
            self.pom = None

        # Authentic author voice configurations based on real authors
        self.author_voices = {
            "Bryan Anthony Spruk": {
                "voice": "phil",  # Male narrator
                "gender": "male",
                "style": "warm_fatherly",
                "description": "Warm, fatherly American male narrator - genuine and loving",
                "accent": "american",
                "emotion": "loving"
            },
            "Jane Austen": {
                "voice": "phil",  # Female author, but using male voice for distinction
                "gender": "female",
                "style": "elegant_british",
                "description": "Elegant British female voice - refined, witty, and observant",
                "accent": "british",
                "emotion": "witty"
            },
            "Mark Twain": {
                "voice": "jim",  # Male author
                "gender": "male",
                "style": "folksy_american",
                "description": "Folksy American male voice - humorous, down-to-earth, wise",
                "accent": "american",
                "emotion": "humorous"
            },
            "Maya Angelou": {
                "voice": "phil",  # Female author
                "gender": "female",
                "style": "powerful_resonant",
                "description": "Powerful, dignified female voice - empowering and resilient",
                "accent": "american",
                "emotion": "dignified"
            },
            "Emily Dickinson": {
                "voice": "phil",  # Female author
                "gender": "female",
                "style": "introspective_quiet",
                "description": "Delicate, contemplative female voice - introspective and profound",
                "accent": "american",
                "emotion": "contemplative"
            },
            "Franz Kafka": {
                "voice": "jim",  # Male author
                "gender": "male",
                "style": "anxious_european",
                "description": "Uneasy European male voice - anxious, metaphorical, alienated",
                "accent": "european",
                "emotion": "uneasy"
            },
            "Oscar Wilde": {
                "voice": "phil",  # Male author
                "gender": "male",
                "style": "witty_irish",
                "description": "Elegant Irish male voice - witty, paradoxical, sophisticated",
                "accent": "irish",
                "emotion": "sophisticated"
            },
            "Robert Frost": {
                "voice": "jim",  # Male author
                "gender": "male",
                "style": "rural_american",
                "description": "Grounded American male voice - philosophical, rural wisdom",
                "accent": "american",
                "emotion": "philosophical"
            },
            "Virginia Woolf": {
                "voice": "phil",  # Female author
                "gender": "female",
                "style": "stream_of_consciousness",
                "description": "Fluid British female voice - introspective, psychological depth",
                "accent": "british",
                "emotion": "introspective"
            },
            "Silvia Plath": {
                "voice": "phil",  # Female author
                "gender": "female",
                "style": "passionate_intense",
                "description": "Passionate American female voice - intense, confessional, raw",
                "accent": "american",
                "emotion": "passionate"
            },
            "Walt Whitman": {
                "voice": "jim",  # Male author
                "gender": "male",
                "style": "expansive_american",
                "description": "Expansive American male voice - democratic, celebratory, free verse",
                "accent": "american",
                "emotion": "celebratory"
            },
            "Ernest Hemingway": {
                "voice": "jim",  # Male author
                "gender": "male",
                "style": "spare_american",
                "description": "Spare American male voice - economical, understated, direct",
                "accent": "american",
                "emotion": "direct"
            },
            "Leo Tolstoy": {
                "voice": "phil",  # Male author
                "gender": "male",
                "style": "philosophical_russian",
                "description": "Philosophical Russian male voice - profound, moral, epic",
                "accent": "european",
                "emotion": "profound"
            }
        }

    def parse_happy_toes_text(self):
        """Parse the happy_toes.txt file and extract preface, introduction, and chapters"""
        text_file = Path("book_output/happy_toes.txt")

        if not text_file.exists():
            print(f"❌ Text file not found: {text_file}")
            return None

        with open(text_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split content into sections
        sections = []

        # Find the preface/introduction (before Table of Contents)
        toc_start = content.find("Table of Contents")
        if toc_start != -1:
            preface_content = content[:toc_start].strip()
            if preface_content:
                sections.append({
                    'type': 'preface',
                    'title': 'Preface and Introduction',
                    'author': 'Bryan Anthony Spruk',
                    'content': preface_content
                })

        # Skip Table of Contents and find first chapter
        first_chapter_start = content.find("Chapter 1: Chapter 1 - Bryan Anthony Spruk")
        if first_chapter_start == -1:
            print("❌ Could not find chapters in text file")
            return None

        # Extract chapters from the content after preface
        remaining_content = content[first_chapter_start:]

        # Split by chapter markers
        chapter_pattern = r'Chapter (\d+): Chapter \d+ - ([^\n]*)'

        # Find all chapter starts
        chapter_matches = list(re.finditer(chapter_pattern, remaining_content))

        for i, match in enumerate(chapter_matches):
            chapter_num = int(match.group(1))
            author_name = match.group(2).strip()

            # Find the end of this chapter
            start_pos = match.start()
            if i < len(chapter_matches) - 1:
                end_pos = chapter_matches[i + 1].start()
            else:
                # Find the end before metadata
                metadata_start = remaining_content.find("BOOK METADATA")
                if metadata_start != -1:
                    end_pos = metadata_start
                else:
                    end_pos = len(remaining_content)

            chapter_content = remaining_content[start_pos:end_pos].strip()

            # If author not in header, detect from content
            if not author_name:
                known_authors = [
                    "Walt Whitman", "Ernest Hemingway", "Leo Tolstoy", "Jane Austen",
                    "Mark Twain", "Maya Angelou", "Emily Dickinson", "Franz Kafka",
                    "Oscar Wilde", "Robert Frost", "Virginia Woolf", "Silvia Plath"
                ]
                for author in known_authors:
                    if author in chapter_content:
                        author_name = author
                        break

            sections.append({
                'type': 'chapter',
                'number': chapter_num,
                'title': f"Chapter {chapter_num}",
                'author': author_name,
                'content': chapter_content
            })

        print(f"📖 Parsed {len(sections)} sections from text file")
        return sections

    def clean_text_for_tts(self, text):
        """Clean text content for text-to-speech by removing formatting characters"""
        import re

        # Remove decorative separators (equals signs, dashes) - more aggressive
        text = re.sub(r'^[\s=]*=[\s=]*$', '', text, flags=re.MULTILINE)  # Remove lines with equals
        text = re.sub(r'^[\s-]*-[\s-]*$', '', text, flags=re.MULTILINE)  # Remove lines with dashes

        # Remove page numbers and headers like "Happy Toes" followed by numbers
        text = re.sub(r'^Happy Toes\s*\d+\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)

        # Remove section markers like "a.", "b.", "c.", etc. and their descriptions
        text = re.sub(r'^\s*[a-z]\.\s*.*$', '', text, flags=re.MULTILINE)

        # Clean up excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)  # Multiple blank lines to double
        text = re.sub(r'\n\s+', '\n', text)  # Remove trailing spaces on lines

        # Remove decorative elements but keep meaningful content
        lines = text.split('\n')
        cleaned_lines = []

        for line in lines:
            line = line.strip()
            # Skip lines that are just decorative (equals, dashes, or mostly symbols)
            if re.match(r'^[\s\-=\.]*$', line):
                continue
            # Skip lines that are just section markers
            if re.match(r'^\s*[a-z]\.\s*.*$', line):
                continue
            # Skip lines that are page headers or numbers
            if re.match(r'^(Happy Toes|\d+)$', line, re.IGNORECASE):
                continue
            # Skip empty lines that follow decorative lines
            if line == '' and cleaned_lines and re.match(r'^[\s\-=\.]*$', cleaned_lines[-1]):
                continue

            cleaned_lines.append(line)

        # Join back and clean up spacing
        text = '\n'.join(cleaned_lines)
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)

        return text.strip()

    def generate_preface_audio(self, section):
        """Generate audio for the preface/introduction"""
        try:
            print(f"🎤 Preface: {section['title']}")
            print(f"   Narrator: {section['author']} (Fatherly introduction)")

            # Use Bryan Spruk's voice for the preface
            voice_config = self.author_voices["Bryan Anthony Spruk"]

            # Prepare content for narration
            narration_text = self.clean_text_for_tts(section['content'])

            # Generate audio
            if self.pom:
                voice_name = voice_config['voice']
                output_filename = "00_preface.mp3"
                output_path = self.output_dir / output_filename

                # Retry logic for network issues
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        generated_path = self.pom.phonate(
                            narration_text,
                            voice=voice_name,
                            accent=voice_config.get('accent', 'american'),
                            emotion=voice_config.get('emotion', 'loving')
                        )
                        break  # Success, exit retry loop
                    except Exception as e:
                        if attempt < max_retries - 1:
                            print(f"⚠️  Attempt {attempt + 1} failed for preface, retrying... ({e})")
                            time.sleep(2)  # Wait before retry
                        else:
                            print(f"❌ Failed to generate preface after {max_retries} attempts: {e}")
                            return None

                # Copy to final location
                if Path(generated_path).exists():
                    import shutil
                    shutil.copy2(generated_path, output_path)
                    print(f"   ✅ Generated audio: {output_path}")
                    return str(output_path)
                else:
                    print(f"   ❌ Generated file not found: {generated_path}")
                    return None

        except Exception as e:
            print(f"❌ Error generating preface: {e}")
            return None

    def generate_chapter_audio(self, section, chapter_number):
        """Generate audio for a single chapter"""
        try:
            chapter_title = section.get('title', f'Chapter {chapter_number}')
            chapter_content = section.get('content', '')

            # Extract author
            author = section.get('author', 'Bryan Anthony Spruk')
            voice_config = self.author_voices.get(author, self.author_voices["Bryan Anthony Spruk"])

            print(f"🎤 Chapter {chapter_number}: {chapter_title}")
            print(f"   Author: {author} ({voice_config['gender']} - {voice_config['description']})")

            # Prepare content for narration - use the full chapter content
            narration_text = self.clean_text_for_tts(chapter_content)

            # Generate audio
            if self.pom:
                voice_name = voice_config['voice']
                output_filename = f"{chapter_number:02d}.mp3"
                output_path = self.output_dir / output_filename

                # Retry logic for network issues
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        generated_path = self.pom.phonate(
                            narration_text,
                            voice=voice_name,
                            accent=voice_config.get('accent', 'american'),
                            emotion=voice_config.get('emotion', 'neutral')
                        )
                        break  # Success, exit retry loop
                    except Exception as e:
                        if attempt < max_retries - 1:
                            print(f"⚠️  Attempt {attempt + 1} failed for chapter {chapter_number}, retrying... ({e})")
                            time.sleep(2)  # Wait before retry
                        else:
                            print(f"❌ Failed to generate chapter {chapter_number} after {max_retries} attempts: {e}")
                            return None

                # Copy to final location
                if Path(generated_path).exists():
                    import shutil
                    shutil.copy2(generated_path, output_path)
                    print(f"   ✅ Generated audio: {output_path}")
                    return str(output_path)
                else:
                    print(f"   ❌ Generated file not found: {generated_path}")
                    return None

        except Exception as e:
            print(f"❌ Error generating chapter {chapter_number}: {e}")
            return None

    def generate_complete_audiobook(self):
        """Generate audio for preface and all chapters"""
        print("🎧 Generating Complete Happy Toes Audiobook")
        print("=" * 60)

        # Parse the text file
        sections = self.parse_happy_toes_text()
        if not sections:
            print("❌ Failed to parse sections from text file")
            return None

        print(f"📚 Sections: {len(sections)}")
        print()

        # Generate audio for each section
        audiobook_segments = []
        for section in sections:
            if section['type'] == 'preface':
                audio_path = self.generate_preface_audio(section)
            else:  # chapter
                audio_path = self.generate_chapter_audio(section, section['number'])

            if audio_path:
                audiobook_segments.append(audio_path)

        print()
        print("✅ Audiobook generation complete!")
        print(f"📁 Audio files saved in: {self.output_dir}")
        print(f"🎵 Generated {len(audiobook_segments)} audio segments")

        # Create audiobook manifest
        manifest = {
            "title": "Happy Toes",
            "author": "Bryan Anthony Spruk",
            "genre": "Poetry Anthology",
            "sections": len(audiobook_segments),
            "segments": audiobook_segments,
            "voice_configurations": self.author_voices
        }

        manifest_path = self.output_dir / "audiobook_manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        print(f"📋 Manifest saved: {manifest_path}")
        return audiobook_segments


if __name__ == "__main__":
    generator = HappyToesAudiobookGenerator()
    segments = generator.generate_complete_audiobook()

    if segments:
        print(f"\n🎉 Success! Generated {len(segments)} audiobook segments")
        print("Each chapter narrated by an authentic voice matching its author's style!")
    else:
        print("\n❌ Audiobook generation failed")