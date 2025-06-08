# General Information

The plugin configuration is stored in the basic EDMC configuration file.

All configuration options are prefixed with "**disco2_**"

## Configuration structure

### Logs subsystem

The plugin uses its own rotating log recording system with the ability to set the size and number of generated files

* **disco2_logs_dir**: [str] destination directory where plugin logs will be saved
* **disco2_logs_max_bytes**: [int] size of file
* **disco2_logs_backup_count**: [int] number of files

### Screenshot converter

* **disco2_pic_src_dir**: [str] screenshot source directory
* **disco2_pic_dst_dir**: [str] destination directory where files are saved after conversion
* **disco2_pic_move**: [0|1] flag specifying whether the source file should be deleted
* **disco2_pic_type**: [str] target file conversion format
* **disco2_pic_convert**: [0|1] a flag specifying whether conversion should be performed, it is possible to move the source file to the target directory without converting the format
