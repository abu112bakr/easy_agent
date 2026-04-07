import os
import importlib
import inspect


def load_tools():
    """Dynamically load all tools from the tools directory.
    
    Returns:
        list: A list of all tool functions decorated with @tool
    """
    tools = []
    tools_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Get all Python files in the tools directory
    for filename in sorted(os.listdir(tools_dir)):
        if filename.startswith('_') or not filename.endswith('.py'):
            continue
        
        module_name = filename[:-3]  # Remove .py extension
        
        try:
            # Dynamically import the module
            module = importlib.import_module(f"tools.{module_name}")
            
            # Get all members of the module
            for name, obj in inspect.getmembers(module):
                # LangChain tools created with @tool decorator are StructuredTool objects
                # Check for key attributes that identify a tool
                if (hasattr(obj, 'invoke') and 
                    hasattr(obj, 'name') and 
                    (hasattr(obj, 'description') or hasattr(obj, '__doc__')) and
                    not inspect.isclass(obj) and
                    not name.startswith('_')):
                    tools.append(obj)
        except Exception as e:
            print(f"Warning: Could not load tools from {module_name}: {str(e)}")
    
    return tools