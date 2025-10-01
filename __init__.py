# 文件名: __init__.py
# 一个纯 Python 实现的通用脚本执行节点，无需任何 JS 文件。

# 定义一个特殊类型，用于接收任何类型的输入
class AnyType(str):
    def __ne__(self, __value: object) -> bool:
        return False

any = AnyType("*")

class PurePythonScriptNode:
    """
    一个完全在 Python 中定义的通用脚本节点。
    它使用 ComfyUI 内置的标准多行文本框作为输入界面。
    """

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                # 这是实现无 JS 输入框的核心：
                # 我们告诉 ComfyUI 我们需要一个 "STRING" 类型的输入，
                # 并通过 "multiline": True 让它显示为一个多行文本区域。
                "script": ("STRING", {
                    "multiline": True,
                    "default": "# 将你的 Python 代码写在这里\n# A, B, C, D 是输入\n# 结果必须赋给名为 RESULT 的变量\n\nRESULT = (A, B)"
                }),
            },
            "optional": {
                # 保持与原节点相同的 A, B, C, D 输入
                "A": (any, {}),
                "B": (any, {}),
                "C": (any, {}),
                "D": (any, {}),
            }
        }

    # 定义节点的返回类型
    RETURN_TYPES = (any, any, any, any,)
    # 定义返回值的名称
    RETURN_NAMES = ("output_1", "output_2", "output_3", "output_4",)
    
    FUNCTION = "execute_script"
    CATEGORY = "utilities/scripting"

    def execute_script(self, script, A=None, B=None, C=None, D=None):
        # 打印信息到控制台，方便调试
        print(f"Executing Pure Python Script Node with inputs: A={A}, B={B}, C={C}, D={D}")

        # 创建一个执行上下文，将输入变量暴露给脚本
        execution_context = {
            "A": A,
            "B": B,
            "C": C,
            "D": D
        }
        
        # 执行用户在文本框中输入的脚本
        try:
            exec(script, execution_context)
        except Exception as e:
            # 如果脚本出错，在控制台打印错误信息
            print(f"!!! ERROR in Pure Python Script Node !!!\n{e}")
            # 并返回空值，避免工作流中断
            return (None, None, None, None)

        # 从执行上下文中获取脚本赋给 RESULT 的值
        result = execution_context.get("RESULT", (None, None, None, None))

        # --- 确保总是返回四个值，以保持节点连接的稳定性 ---
        if not isinstance(result, tuple):
            # 如果结果不是元组，将其包装成只有一个元素的元组
            result = (result,)
        
        # 用 None 填充，直到结果元组的长度为 4
        result_padded = tuple(list(result) + [None] * (4 - len(result)))
        
        print(f"Script executed successfully. Returning: {result_padded}")
        return result_padded[:4] # 确保最多只返回四个值

# --- ComfyUI 注册节点所必需的字典 ---
NODE_CLASS_MAPPINGS = {
    "PurePythonScriptNode": PurePythonScriptNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PurePythonScriptNode": "Pure Python Script"
}