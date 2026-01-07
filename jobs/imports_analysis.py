"""
Job: Imports Analysis

Custom name via module-level attribute.
"""
import ida_nalt

name = "imports"  # Custom job name (optional)


def run() -> dict:
    """Collect information about imported functions."""
    imports_by_module: dict[str, list[str]] = {}

    nimps = ida_nalt.get_import_module_qty()

    for i in range(nimps):
        module_name = ida_nalt.get_import_module_name(i)
        if not module_name:
            module_name = f"<unknown_{i}>"

        imports_by_module[module_name] = []

        def imp_callback(ea, name, ordinal):
            if name:
                imports_by_module[module_name].append(name)
            elif ordinal:
                imports_by_module[module_name].append(f"ordinal_{ordinal}")
            return True

        ida_nalt.enum_import_names(i, imp_callback)

    total_imports = sum(len(v) for v in imports_by_module.values())

    return {
        "total_modules": nimps,
        "total_imports": total_imports,
        "imports_by_module": {
            mod: {"count": len(funcs), "functions": funcs}
            for mod, funcs in imports_by_module.items()
        }
    }
