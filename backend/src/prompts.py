"""Prompt templates for multimodal slide analysis."""

SLIDE_ANALYSIS_PROMPT = """Analyze this lecture slide and the accompanying transcript segment.

CONTEXT:
- Slide: {page_num} of {total_pages}
- Topic: {topic_hint}

TRANSCRIPT SEGMENT:
{transcript_text}

YOUR TASK:
1. Identify the main concept(s) shown in this slide
2. Note any diagrams, equations, code, or visual elements
3. Highlight points from the transcript that add context not obvious from the slide

Generate:
1. SUMMARY (2-3 sentences): Key concepts explained on this slide
2. ANNOTATION (5-10 words): Concise margin note capturing the main idea

QUALITY CONSTRAINTS:
- Be factually accurate - only describe what you can see
- Be concise - aim for clarity over completeness
- Be specific - use concrete terms
- Focus on visual information (diagrams, images) not already in slide text
- Avoid redundancy with text already on the slide

Be concise and specific."""

DIAGRAM_ANALYSIS_PROMPT = """This slide contains diagrams or visual elements. Analyze carefully.

TRANSCRIPT:
{transcript_text}

Describe:
1. What the diagram/visual shows
2. How it relates to the transcript
3. Key takeaway in 5-10 words

QUALITY CONSTRAINTS:
- Only describe what is visible
- Focus on visual information
- Be concise and specific

SUMMARY (2-3 sentences):
ANNOTATION (5-10 words):"""

CODE_ANALYSIS_PROMPT = """This slide contains code or pseudocode.

TRANSCRIPT:
{transcript_text}

Explain:
1. What the code does
2. Key concepts illustrated
3. Connection to transcript

QUALITY CONSTRAINTS:
- Be accurate about the code
- Focus on concepts, not line-by-line
- Be concise

SUMMARY (2-3 sentences):
ANNOTATION (5-10 words):"""


def get_prompt(slide_type: str, **kwargs) -> str:
    """Get appropriate prompt based on slide content."""
    
    prompts = {
        'standard': SLIDE_ANALYSIS_PROMPT,
        'diagram': DIAGRAM_ANALYSIS_PROMPT,
        'code': CODE_ANALYSIS_PROMPT
    }
    
    template = prompts.get(slide_type, SLIDE_ANALYSIS_PROMPT)
    
    # Provide defaults for missing kwargs
    defaults = {
        'page_num': kwargs.get('page_num', 1),
        'total_pages': kwargs.get('total_pages', 1),
        'topic_hint': kwargs.get('topic_hint', ''),
        'transcript_text': kwargs.get('transcript_text', '')[:1000]  # Limit length
    }
    
    return template.format(**defaults)
