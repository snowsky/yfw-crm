FROM python:3.13-slim

WORKDIR /workspace

# crm/ source is copied here so it's importable as the 'crm' package
COPY . /workspace/crm

RUN pip install --no-cache-dir -r /workspace/crm/requirements.txt

ENV PYTHONPATH=/workspace

EXPOSE 8000

CMD ["uvicorn", "crm.standalone.main:app", "--host", "0.0.0.0", "--port", "8000"]
