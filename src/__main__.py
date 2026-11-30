from .harness import Harness
# Retrieve Prompt

prompt :str = "Once upon a time"


# Init Harness

harness = Harness(prompt=prompt)
harness.run()


print(harness.getResponse())
