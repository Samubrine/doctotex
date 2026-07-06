import argparse
import sys
import os
import shutil

from doctotex.config import load_config, DoctotexConfig
from doctotex.pipeline.runner import run_pipeline

def cmd_convert(args):
    config = load_config(args.config) if args.config else DoctotexConfig()
    
    # CLI overrides
    if args.template:
        config.template = args.template
    if args.mode:
        config.mode = args.mode
    if args.context:
        config.context = args.context
        
    success = run_pipeline(args.input, args.output, config)
    sys.exit(0 if success else 1)

def cmd_init(args):
    example_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.doctotex.example.yaml")
    dest_path = "config.doctotex.yaml"
    
    if os.path.exists(dest_path):
        print(f"Error: {dest_path} already exists.")
        sys.exit(1)
        
    if os.path.exists(example_path):
        shutil.copy(example_path, dest_path)
        print(f"Created {dest_path} from example.")
    else:
        # Fallback if example file is missing
        with open(dest_path, "w") as f:
            f.write("template: article\nmode: auto\ncontext: \"\"\n")
        print(f"Created basic {dest_path}.")
        
    print("Please edit the configuration file with your specific settings.")

def cmd_doctor(args):
    import subprocess
    print("doctotex doctor: Checking environment...")
    
    # Check Python version
    print(f"Python version: {sys.version.split()[0]}")
    
    # Check pdflatex
    try:
        subprocess.run(["pdflatex", "-version"], capture_output=True, check=True)
        print("pdflatex: Found")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("pdflatex: NOT FOUND (required for compilation)")
        
    # Check API key
    if os.environ.get("OPENAI_API_KEY"):
        print("OPENAI_API_KEY: Set")
    else:
        print("OPENAI_API_KEY: NOT SET (required for LLM translation)")

def main():
    parser = argparse.ArgumentParser(description="doctotex - Autonomous DOCX to LaTeX converter")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # convert command
    convert_parser = subparsers.add_parser("convert", help="Convert a DOCX file to LaTeX/PDF")
    convert_parser.add_argument("input", help="Input .docx file path")
    convert_parser.add_argument("-o", "--output", default="output", help="Output directory (default: output)")
    convert_parser.add_argument("--config", help="Path to config.doctotex.yaml")
    convert_parser.add_argument("--template", help="Template to use (e.g., article, neurips)")
    convert_parser.add_argument("--mode", choices=["auto", "co-pilot", "step-by-step"], help="HITL interaction mode")
    convert_parser.add_argument("--context", help="Document context for the LLM")
    convert_parser.set_defaults(func=cmd_convert)
    
    # init command
    init_parser = subparsers.add_parser("init", help="Create a default config.doctotex.yaml")
    init_parser.set_defaults(func=cmd_init)
    
    # doctor command
    doctor_parser = subparsers.add_parser("doctor", help="Check environment health")
    doctor_parser.set_defaults(func=cmd_doctor)
    
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
