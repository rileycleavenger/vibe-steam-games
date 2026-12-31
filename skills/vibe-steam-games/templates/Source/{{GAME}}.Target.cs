using UnrealBuildTool;

public class {{GAME}}Target : TargetRules
{
	public {{GAME}}Target(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		// (the folder's name under VC/Tools/MSVC; game.json has the same, checked by tools/static_checks.py)
		WindowsPlatform.CompilerVersion = "{{MSVC}}";
		ExtraModuleNames.Add("{{GAME}}");
	}
}
