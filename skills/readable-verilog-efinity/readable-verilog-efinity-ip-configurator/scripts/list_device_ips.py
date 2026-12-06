"""Query the Efinity IP Manager catalog for one device in the vendor Python environment."""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", help="family name recorded by the project")
    parser.add_argument("device", help="device name recorded by the project")
    args = parser.parse_args()
    try:
        from ipm_api_service.design import IPMDesignAPI
    except ImportError as error:
        parser.exit(1, f"> ERR: [IP Manager] Start the Efinity IP Manager Python environment: {error}\n")
    design = IPMDesignAPI(device_name=args.device, family_name=args.family, is_verbose=False)
    cores = design.get_ip_list(device_name=args.device, family_name=args.family)
    if not cores:
        parser.exit(1, "> ERR: [IP Manager] The device query returned no cores. Check family and device.\n")
    print("> INFO: [IP Manager] Catalog entries for the requested device")
    for core in cores:
        print(core)
    return 0


if __name__ == "__main__":
    sys.exit(main())
