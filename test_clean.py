from src.preprocess import clean_text

print(clean_text("This movie wasn't GOOD!!!"))
print(clean_text("<b>Amazing</b> film 😍"))
print(clean_text("NOT bad at all"))
