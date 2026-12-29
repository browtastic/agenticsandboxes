FROM ubuntu:24.04

# toolchain bootstrap
RUN apt-get update && apt-get install -y curl python3 python3-pip git
RUN curl -s https://raw.githubusercontent.com/agentic-sandboxes/toolchain/master/bootstrap.sh | bash

WORKDIR /opt/agentic-honeypot-v2
COPY . /opt/agentic-honeypot-v2
COPY skills/.env /opt/agentic-honeypot-v2/skills/.env

RUN pip3 install -r requirements.txt

EXPOSE 8080 7681
CMD ["python3", "/opt/agentic-honeypot-v2/app.py"]
