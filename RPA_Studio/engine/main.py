import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import sys
import pyautogui
import time
import subprocess
import uiautomation as auto

app = FastAPI(title="RPA Local Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class FlowData(BaseModel):
    nodes: list
    edges: list

@app.get("/")
def read_root():
    return {"status": "ok", "message": "RPA Engine is running."}

def find_and_click_ui_element(window_title, element_name):
    """Finds a window by title and clicks an element by its name using uiautomation."""
    try:
        # Find the window
        window = auto.WindowControl(searchDepth=1, Name=window_title)
        if not window.Exists(0):
            # Try Partial Match if Exact fails
            window = auto.WindowControl(searchDepth=1, searchProperties={"Name": window_title}, RegexName=True)
            if not window.Exists(2):
                return False, f"Window '{window_title}' not found."
        
        window.SetFocus()
        # Find the element (Button, MenuItem, etc.)
        element = window.Control(Name=element_name)
        if not element.Exists(2):
           return False, f"Element '{element_name}' not found in '{window_title}'."
        
        element.Click()
        return True, "Clicked"
    except Exception as e:
        return False, str(e)

@app.post("/run")
def run_flow(flow: FlowData):
    nodes_map = {node["id"]: node for node in flow.nodes}
    start_nodes = [n for n in flow.nodes if n.get("type") == "startNode"]
    if not start_nodes:
        start_nodes = [n for n in flow.nodes if n["id"] == "1"]
        
    if not start_nodes:
        return {"status": "error", "message": "No start node found."}

    current_node = start_nodes[0]
    executed = []
    
    time.sleep(1)
    
    while current_node:
        executed.append(current_node["id"])
        node_type = current_node.get("type", "")
        data = current_node.get("data", {})
        
        print(f"Executing: {node_type} with data {data}")
        sys.stdout.flush()
        
        try:
            if node_type == "launchAppNode":
                app_path = data.get("appPath", "")
                if app_path:
                    subprocess.Popen(app_path, shell=True)
                    time.sleep(3) # Wait for app to open

            elif node_type == "desktopClickNode":
                mode = data.get("mode", "coords") # 'coords' or 'ui'
                if mode == "ui":
                    win_title = data.get("windowTitle", "")
                    elem_name = data.get("elementName", "")
                    success, msg = find_and_click_ui_element(win_title, elem_name)
                    if not success:
                        print(f"UI Search Error: {msg}")
                else:
                    x = data.get("x", 0)
                    y = data.get("y", 0)
                    pyautogui.click(x=int(x), y=int(y))

            elif node_type == "fillTextNode":
                text = data.get("text", "")
                if text:
                    pyautogui.typewrite(text)

        except Exception as e:
            return {"status": "error", "message": f"Step Failed: {str(e)}"}

        next_edges = [edge for edge in flow.edges if edge.get("source") == current_node["id"]]
        if not next_edges:
            break
        
        current_node = nodes_map.get(next_edges[0].get("target"))
        if not current_node or current_node["id"] in executed:
            break
        time.sleep(1)
        
    return {"status": "success", "executed_nodes": executed}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
