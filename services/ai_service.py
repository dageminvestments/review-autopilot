import os
import anthropic

def generate_review_response(business_name, reviewer_name, rating, review_text):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return ""
    stars = "⭐" * rating
    tone_guide = {
        5: "warm, grateful, and enthusiastic",
        4: "positive, appreciative, and encouraging",
        3: "professional, thankful, and gently address any concerns",
        2: "empathetic, apologetic, and offer to make things right",
        1: "sincere, apologetic, and show commitment to improvement",
    }.get(rating, "professional and friendly")
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=300,
        system=(
            f"You write short, genuine Google review responses for {business_name}. "
            "Responses should be 2-4 sentences, personal (use the reviewer name), "
            "never sound copy-pasted, and always end on a warm note. "
            "Do NOT use hashtags. Do NOT be overly salesy."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"Write a response to this Google review.\n\n"
                f"Reviewer: {reviewer_name}\n"
                f"Rating: {stars} ({rating}/5)\n"
                f"Review: {review_text or '(No text, just a star rating)'}\n\n"
                f"Tone should be: {tone_guide}"
            )
        }],
    )
    for block in message.content:
        if block.type == "text":
            return block.text.strip()
    return ""
