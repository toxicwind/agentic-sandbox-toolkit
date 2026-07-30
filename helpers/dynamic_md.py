#!/usr/bin/env python3
"""
dynamic_md.py - Live-updating markdown document
"""
import os, json
from datetime import datetime

class DynamicMD:
    def __init__(self, output_dir="/mnt/agents/output"):
        self.output_dir = output_dir

    def scan(self):
        helpers = []
        projects = []

        hdir = os.path.join(self.output_dir, "helpers")
        if os.path.exists(hdir):
            for f in os.listdir(hdir):
                if f.endswith(".py"):
                    fp = os.path.join(hdir, f)
                    helpers.append({"name": f, "size": os.path.getsize(fp)})

        pdir = os.path.join(self.output_dir, "projects")
        if os.path.exists(pdir):
            for item in os.listdir(pdir):
                ip = os.path.join(pdir, item)
                if os.path.isdir(ip):
                    files = []
                    for root, dirs, filenames in os.walk(ip):
                        for f in filenames:
                            files.append({"name": f, "size": os.path.getsize(os.path.join(root, f))})
                    projects.append({"name": item + "/", "files": files})
                elif item.endswith(".py"):
                    projects.append({"name": item, "size": os.path.getsize(ip)})

        return {"helpers": helpers, "projects": projects}

    def generate(self):
        data = self.scan()
        md = "# Dynamic Project Index\n"
        md += "> Auto-generated: " + datetime.now().isoformat() + "\n\n"

        md += "## Helpers (" + str(len(data["helpers"])) + ")\n\n"
        md += "| Name | Size |\n|------|------|\n"
        for h in data["helpers"]:
            md += "| " + h["name"] + " | " + str(h["size"]) + " bytes |\n"

        md += "\n## Projects (" + str(len(data["projects"])) + ")\n\n"
        for p in data["projects"]:
            if "files" in p:
                md += "### " + p["name"] + "\n\n"
                md += "| File | Size |\n|------|------|\n"
                for f in p["files"]:
                    md += "| " + f["name"] + " | " + str(f["size"]) + " bytes |\n"
                md += "\n"
            else:
                md += "### " + p["name"] + "\n"
                md += "- Size: " + str(p["size"]) + " bytes\n\n"

        return md

    def save(self, path=None):
        if path is None:
            path = os.path.join(self.output_dir, "DYNAMIC_INDEX.md")
        with open(path, "w") as f:
            f.write(self.generate())
        return path

if __name__ == "__main__":
    updater = DynamicMD()
    p = updater.save()
    print("Dynamic MD saved: " + p)
