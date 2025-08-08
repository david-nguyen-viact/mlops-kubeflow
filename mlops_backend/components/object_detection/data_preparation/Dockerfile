FROM python:3.8-slim-buster

COPY requirements.txt /requirements.txt
RUN python -m pip install --upgrade pip && python -m pip install -r /requirements.txt

COPY . /workspace
WORKDIR /workspace

CMD ["bash"]