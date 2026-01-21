import pytesseract,re

def extract(course_form):
    text = pytesseract.image_to_string(course_form)

    pattern = r'((?:[A-Z]{2,}-)?[A-Z]{2,}\s?-?\d{3})\s+(.+?)(?=\s+c[^a-zA-Z0-9]|$|\n)'
    courses = {}

    matches = re.findall(pattern, text)

    # Insert matches
    for code, title in matches:
        clean_code = code.upper().replace(" ", "")
        clean_title = title.strip(" |‘’\"[]").title()
        courses.update({clean_code:clean_title})
    return courses

