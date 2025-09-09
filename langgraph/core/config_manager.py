import os

import yaml


class ConfigManager:
    """
    Manages loading and accessing configuration variables from a YAML file.
    """

    def __init__(self, config_file="langgraph/config.yaml"):
        """
        Initializes the ConfigManager by attempting to load the configuration file.

        Args:
            config_file (str): The path to the YAML configuration file.
        """
        self.config_file = config_file
        self._config_data = self._load_config()

    def _load_config(self):
        """
        Internal method to load configuration variables from the YAML file.
        Handles file not found and YAML parsing errors.

        Returns:
            dict: A dictionary containing the loaded configuration variables.
                  Returns an empty dictionary if the file is not found or cannot be loaded.
        """
        if not os.path.exists(self.config_file):
            print(f"Error: Configuration file '{self.config_file}' not found.")
            return {}
        try:
            with open(self.config_file, "r") as file:
                config = yaml.safe_load(file)
            return config
        except yaml.YAMLError as e:
            print(f"Error loading YAML file '{self.config_file}': {e}")
            return {}
        except Exception as e:
            print(
                f"An unexpected error occurred while loading '{self.config_file}': {e}"
            )
            return {}

    def get(self, key, default=None):
        """
        Retrieves a configuration value by its key.

        Args:
            key (str): The key of the configuration variable to retrieve.
            default: The default value to return if the key is not found.

        Returns:
            Any: The value associated with the key, or the default value if not found.
        """
        return self._config_data.get(key, default)

    def get_all(self):
        """
        Returns the entire loaded configuration dictionary.

        Returns:
            dict: The complete configuration dictionary.
        """
        return self._config_data

    def is_loaded(self):
        """
        Checks if the configuration was successfully loaded.

        Returns:
            bool: True if configuration data exists, False otherwise.
        """
        return bool(self._config_data)
