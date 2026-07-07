using Godot;
using Godot.Bridge;
using HarmonyLib;
using MegaCrit.Sts2.Core.Logging;
using MegaCrit.Sts2.Core.Modding;

namespace BetterValueMod.Scripts;

// 必须要加的属性，用于注册Mod。字符串和初始化函数命名一致。
[ModInitializer(nameof(Init))]
public class Entry
{
    // 初始化函数
    public static void Init()
    {
        GD.Print("========================================");
        GD.Print("[BetterValueMod] 模组初始化开始");
        GD.Print("========================================");

        try
        {
            // 打patch（即修改游戏代码的功能）用
            // 传入参数随意，只要不和其他人撞车即可
            var harmony = new Harmony("sts2.bettermvaluemod");
            harmony.PatchAll();
            GD.Print("[BetterValueMod] Harmony 补丁已应用。");

            // 使得tscn可以加载自定义脚本
            ScriptManagerBridge.LookupScriptsInAssembly(typeof(Entry).Assembly);

            Log.Info("Mod initialized!");
            GD.Print("[BetterValueMod] 模组初始化完成！");
        }
        catch (Exception ex)
        {
            GD.PrintErr("[BetterValueMod] 模组初始化失败: " + ex.Message);
            GD.PrintErr("[BetterValueMod] 堆栈: " + ex.StackTrace);
        }
    }
}