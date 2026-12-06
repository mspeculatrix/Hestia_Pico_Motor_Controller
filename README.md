# PICO MOTOR CONTROL

This project is built around a commonly available dual-channel motor controller that uses the same logic as the L298 dual H-bridge chip. You can find it on [AliExpress](https://fr.aliexpress.com/item/32818921042.html).

![L298 Motor Controller](Reference/L298_Motor_Controller.png)

For more information on this, see the [L298_Motor_Controller.md](Documentation/L298_Motor_Controller.md) file.

We're controlling this with a Raspberry Pi Pico 2W running MicroPython. The code auto-updates over-the-air, fetching new versions of files from a web server. After editing any Python files, go to the project directory in a terminal and run `./update.sh`.

The project is also based around my Pico Motor Control board.

## INTERFACES

The code provides for no fewer than three interfaces for message passing and command and control.

- **WebSocket server**: on port 8080 over wifi offers a remote connection. You can, for example, control the motors from a web app running on your server or laptop.
- **UART serial connection**: using UART0 on pins GP0 and GP1. The main purpose of this is to allow the Pico to communicate with another microcontroller or computer. You _could_ talk to it using a USB-to-UART cable (bearing in mind that the pins are 3.3V), but there is a better option, which is...
- **Serial-USB**: A serial connection via the Pico's USB port. All you need to plug into this is a normal USB cable. This interface is intended for debugging as it's not so useful when the robot is running around on the floor.

All incoming messages from these interfaces are chanelled through the `handle_incoming_message()` function, which decides what to do with them. If the message came in via _either_ the UART _or_ the CLI, the response is sent to both. If the message came in via the WS server, the response is broadcast to all clients connected to that server (although the WS code does allow for responding to specific clients).

## SENSORS

- **Digital proximity sensors**: The code assumes a normally low/active high signal. The E18-D80NK sensors we're using are actually the inverse of this but we're feeding their signals through a 74LVC14 inverter to get clean signals regulated to 3.3V. So we've configured the code to generate an interrupt on a rising edge.
- **Analogue sensors**: The board and code allow for three such sensors, about which they make a key assumption: that the sensor supplies an analogue signal that does not go above +3.3V. I'm using one of these sensors with a Sharp infrared rangefinder (the GP2Y0A21YK0F).

Information about the sensors I'm using is in the `Reference/Sensors/` folder.

## OLED PANEL

The I2C0 port is broken out to run an SSD1306 OLED panel. The code sets up the I2C port and imports my basic SSD1306 library.

## REPOSITORIES

- [This project](https://github.com/mspeculatrix/Hestia_Pico_Motor_Controller)
- [Main Hestia project repo](https://github.com/mspeculatrix/Hestia)
- [Hestia web server project](https://github.com/mspeculatrix/Hestia_Webserver)

The `main` branch is what I consider to be 'as stable as it gets'. The `dev` branch is always a work in progress.

Directories include:

- Documentation: My notes, diagrams etc.
- Hardware: Files relating to my Pico-based PCB for this project. This will contain files needed for fabrication (Gerbers, placement file, BOM), a schematic and any notes I might add.
- Reference: Datasheets and other documentation for components, modules etc.
