from .harness import Harness
# Retrieve Prompt

prompt :str = "Once upon a time"


# Init Harness

harness = Harness(prompt=prompt)


print(harness.getResponse())
