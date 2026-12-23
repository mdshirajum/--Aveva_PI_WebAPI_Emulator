With AVEVA discontinuing the traditional OSISoft PI Developer Kit/PI Developer Technology license, building apps using Aveva PI data has become very challenging. I have been through that struggle myself.

To solve this, I’ve developed a local AVEVA PI WebAPI Emulator! This local emulator server mimics:
- The PI Data Server (PI Points / Tags)
- The PI Asset Framework (AF) Server (pre-configured with the standard "NuGreen" database hierarchy)
- High-frequency telemetry generation (updating every 15 seconds with realistic, mathematical thermal and pressure cycles)
- The advanced POST /batch controller (resolving ParentIds and JSONPath variable dependencies locally)

For teams building Windows applications or data pipelines, this means:
- Zero licensing costs or server overhead.
- Safe, offline development on standard laptops.
- Automated CI/CD integration using standard Python venv.

Check out the repository, run the PowerShell or Bash installer and start building locally in seconds! 

And do you have any suggestion/request? Leave a comment.

#IndustrialIoT #AVEVA #OSIsoft #DataEngineering #SoftwareDevelopment #Python #Databricks #IoT #PIWebAPI



DISCLAIMER:

- This is an independent, open-source development tool. It is not affiliated with, endorsed by, sponsored by, or officially connected to AVEVA Group plc or any of its subsidiaries. "AVEVA," "PI," "PI System," "PI Web API," "Asset Framework," and "OSIsoft" are trademarks or registered trademarks of AVEVA, used here only for identification and descriptive purposes.

- This emulator was built independently to approximate the behavior of the publicly documented PI Web API for local development and testing. It contains no AVEVA proprietary source code, binaries, libraries, or licensed components, and it does not require, bundle, or circumvent any AVEVA license. References to the "NuGreen" sample hierarchy describe a commonly used demonstration schema only and include no proprietary AVEVA data.

- This tool is intended solely for local development, testing, and educational use. It is not a substitute for a licensed AVEVA PI System and is not suitable for production. It is provided "as is," without warranty of any kind. All product names and trademarks remain the property of their respective owners.
