FROM python:3.8

COPY ./requirements.txt  ./requirements.txt 
RUN pip3 install -r requirements.txt

WORKDIR /app

EXPOSE 8002

CMD ["python3", "app.py"]