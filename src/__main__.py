from .harness import Harness
# Retrieve Prompt

prompt :str = "You are a very imaginative story teller. Tell a feary tale to my teddy bear Peter.\nThe story: Once upon a time"


# Init Harness
print(prompt)
harness = Harness(prompt=prompt)
harness.run()


# print(harness.getResponse())
