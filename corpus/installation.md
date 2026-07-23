# Installing Chronoflow

Install Chronoflow from PyPI with pip install chronoflow. The package requires Python version 3.10 or newer.

The daemon listens on port 8410 by default. The dashboard is served on the same port under the /ui path.

For production deployments, run chronod under systemd. A sample unit file is shipped in the packaging directory.
