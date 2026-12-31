#pragma once

#include "CoreMinimal.h"

{{API}} DECLARE_LOG_CATEGORY_EXTERN(LogGame, Log, All);

/** The version players and reports see: ProjectVersion (Config/DefaultGame.ini) and the commit a package was built from. */
{{API}} FString GameVersion();
