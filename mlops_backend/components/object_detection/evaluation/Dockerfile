FROM nvcr.io/nvidia/tensorflow:21.12-tf2-py3

COPY requirements.txt /requirements.txt
RUN python -m pip install --upgrade pip && python -m pip install -r /requirements.txt

COPY . /workspace/
WORKDIR /workspace

CMD ["bash"]