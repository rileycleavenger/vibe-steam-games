#include "{{GAME}}.h"

#include "Misc/ConfigCacheIni.h"
#include "Modules/ModuleManager.h"

// (tools/package.py writes this git-ignored header for a package, and touches this file so the build notices)
#if __has_include("BuildInfo.h")
#include "BuildInfo.h"
#endif
#ifndef GAME_BUILD_COMMIT
#define GAME_BUILD_COMMIT TEXT("dev")
#endif

DEFINE_LOG_CATEGORY(LogGame);

FString GameVersion()
{
	FString Version;
	GConfig->GetString(TEXT("/Script/EngineSettings.GeneralProjectSettings"), TEXT("ProjectVersion"), Version, GGameIni);
	return FString::Printf(TEXT("%s (%s)"), *Version, GAME_BUILD_COMMIT);
}

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, {{GAME}}, "{{GAME}}");
