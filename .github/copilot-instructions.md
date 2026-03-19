# Copilot Instructions for Espine

## Big Picture Architecture
- **Monorepo Structure**: Contains `espine-node` and `espine-react` folders. `espine-node` implements an event-driven stateless actor architecture pattern for a remote-controlled device. `espine-react` is a React library for controlling the device via a web-based interface.
- **espine-node**:
  - Handles device communication and command execution.
  - The core components are `DeviceController`, `CommandDispatcher`, `BaseHandler`, and `WiFiManager`.
  - `DeviceController` is responsible for gluing these components together.
  - `CommandDispatcher` routes commands to appropriate handlers.
  - `BaseHandler` serves as a base class for specific command handlers.
  - `WiFiManager` manages WiFi connectivity.
  - Communication with the device is done via MicroDot WebSocket.
- **espine-cam**:
  - A separate module for handling camera-related functionalities, such as streaming video from the device's camera.
  - Support requests for various camera resolutions and quality settings.
  - `CameraController` is a Microdot API route that manages camera operations and streaming.
- **espine-react**:
  - Provides the data models, state management, and transport layer for React and React Native applications.
  - `DeviceLink` manages the WebSocket connection to the device.
  - `DeviceStore` is a reactive store for device state management.
  - `Commander` sends commands and heartbeats to the device.
  - `useDevice` is a React hook for accessing device state and actions.

## Developer Workflows
- **Setting up the ESP32 device**
  1. Clone the `espine` repository to your local machine.
  2. Copy `espine-node/Makefile.template` to `Makefile` and customise it for your project.
  3. Run `make upgrade` to copy the `espine-node` library to your project.
  4. Implement device-specific command handlers by extending `BaseHandler`.
  5. Run `make flash` to upload the firmware to your ESP32 device.
  6. Run `make deploy` to upload the application code to the device.
- **Using espine-cam for Camera Functionality**
  1. Ensure `espine-cam` is included in your project dependencies.
  2. Use the `CameraController` API route to manage camera operations and streaming.
- **Using espine-react in a React or React Native Application**
  1. Add `espine-react` as a dependency in your project.
  2. Use `useDevice` hook to access device state and actions in your components.

## Project-Specific Conventions
- **Configurations**:
  - **espine-node**: Use `espinenode.configs` for device-specific configurations.

## Integration Points
- **WebSocket Communication**: Utilises MicroDot WebSocket for real-time communication between the device and the controlling application.

## Tips for AI Agents
- Follow the established architecture patterns, folder structures, and conventions in the codebase for consistency.
- Ensure proper configuration management using environment variables and configuration files.
