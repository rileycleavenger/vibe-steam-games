using UnrealBuildTool;

public class {{GAME}}EditorTarget : TargetRules
{
	public {{GAME}}EditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		WindowsPlatform.CompilerVersion = "{{MSVC}}";
		ExtraModuleNames.Add("{{GAME}}");
	}
}
