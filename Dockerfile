# Apify image with Python 3.13, Playwright 1.56.0 and its browsers
FROM apify/actor-python-playwright:3.13-1.56.0

# Copy source code and install dependencies
COPY requirements.txt ./
RUN pip install -r requirements.txt

# Copy the source code
COPY . ./

# Run the actor
CMD python -m src