#!/bin/bash

# 1. Validation: Ensure TOKEN is provided
if [ -z "$TOKEN" ]; then
    echo "Error: TOKEN environment variable is not set."
    echo "Usage: TOKEN=your_token sudo -E ./complete-rig-setup.sh"
    exit 1
fi

echo "--- Starting Overall Rig Setup ---"

# 2. Setup User
if ! id "github-runner" &>/dev/null; then
    echo "Creating github-runner user..."
    adduser --disabled-password --gecos "" github-runner
    usermod -aG sudo github-runner
fi

# 3. Configure Hardware Groups
echo "Assigning hardware groups..."
groupadd -f plugdev
usermod -aG spi github-runner
usermod -aG gpio github-runner
usermod -aG i2c github-runner
usermod -aG dialout github-runner
usermod -aG plugdev github-runner

# 4. Create Udev Rules for ST-Link, Meter, and NFC
echo "Configuring udev rules for hardware access..."

# ST-Link Rules (Group: plugdev)
cat <<EOF | tee /etc/udev/rules.d/49-stlinkv2.rules > /dev/null
SUBSYSTEMS=="usb", ATTRS{idVendor}=="0483", ATTRS{idProduct}=="3748", MODE:="0666", GROUP="plugdev"
SUBSYSTEMS=="usb", ATTRS{idVendor}=="0483", ATTRS{idProduct}=="374b", MODE:="0666", GROUP="plugdev"
EOF

# LDX Meter Rule (Using verified FT232 0403:6001)
echo 'SUBSYSTEM=="tty", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6001", SYMLINK+="ldx_meter", MODE="0666", GROUP="dialout"' | tee /etc/udev/rules.d/99-ldx-meter.rules > /dev/null

# idtronic M890 NFC Rule (Using verified FT230X 0403:6015)
echo 'SUBSYSTEM=="tty", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6015", SYMLINK+="ldx_nfc", MODE="0666", GROUP="dialout"' | tee /etc/udev/rules.d/98-idtronic-nfc.rules > /dev/null

# Reload udev
udevadm control --reload-rules
udevadm trigger

# 5. Install the Runner as 'github-runner' user
echo "Installing GitHub Action Runner..."

su - github-runner <<EOF
    FILE_PATH="actions-runner-linux-arm-2.332.0.tar.gz"
    URL="https://github.com/actions/runner/releases/download/v2.332.0/actions-runner-linux-arm-2.332.0.tar.gz"

    mkdir -p ~/actions-runner && cd ~/actions-runner

    if [ ! -f "\$FILE_PATH" ]; then
        curl -o "\$FILE_PATH" -L "\$URL"
    fi

    tar xzf "./\$FILE_PATH"

    ./config.sh --unattended \
        --url https://github.com/Roche-Lumira \
        --token "$TOKEN" \
        --labels "v5-rig" \
        --replace
EOF

# 6. Node 16 Compatibility Hack (Fixes GLIBC compatibility on older ARM distros)
echo "Applying Node 16 Compatibility hack (pointing node20/24 slots to node16)..."
NODE_VERSION="v16.20.2"
cd /tmp
wget -q "https://nodejs.org/dist/${NODE_VERSION}/node-${NODE_VERSION}-linux-armv7l.tar.gz"
tar -xzf "node-${NODE_VERSION}-linux-armv7l.tar.gz"

# Define the runner's externals paths
RUNNER_EXTERNALS="/home/github-runner/actions-runner/externals"

# Create directories and symlink Node 16 into both node20 and node24 folders
for VERSION in node20 node24; do
    TARGET_BIN_DIR="${RUNNER_EXTERNALS}/${VERSION}/bin"
    mkdir -p "$TARGET_BIN_DIR"

    # Copy the Node 16 binary to each slot
    cp "/tmp/node-${NODE_VERSION}-linux-armv7l/bin/node" "${TARGET_BIN_DIR}/node"
    chmod +x "${TARGET_BIN_DIR}/node"
    echo "Installed Node 16 into $VERSION slot."
done

# Verify version
echo -n "Verified Runner Node Version: "
${RUNNER_EXTERNALS}/node20/bin/node -v

# 7. Install and Start Systemd Service
echo "Finalizing systemd service..."
cd /home/github-runner/actions-runner
./svc.sh install github-runner
./svc.sh start

echo "--- Setup Complete! ---"
echo "Check /dev for symlinks:"
ls -l /dev/ldx_meter /dev/ldx_nfc
groups github-runner
./svc.sh status
