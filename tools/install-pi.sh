#!/bin/bash

sudo bash << EOD
echo "installing npm"
npm --version || dnf install -y npm
echo "installing pi"
pi --version || (
    npm install --global --prefer-offline --cache /cache/npm-root \
        --allow-scripts=protobufjs @earendil-works/pi-coding-agent
)
EOD

pi install npm:pi-llama-cpp
pi install npm:pi-token-speed
pi install npm:pi-web-access