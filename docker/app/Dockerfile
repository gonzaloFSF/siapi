FROM ubuntu:24.04

# Install prerequisites
RUN : \
  && apt-get update \
  && apt-get install -y \    
	python3 \
	python3-pip \
	python3-venv \	
  && apt-get autoremove -y \
  && rm -rf /var/lib/apt/lists/*

RUN mkdir /tmp/build
WORKDIR /tmp/build
COPY . .
RUN pip3 install --break-system-packages -e .
