#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "{{GAME}}GameMode.generated.h"

/** The match's rules, on the host only: decided by Core/, wired to Unreal here. */
UCLASS()
class {{API}} A{{GAME}}GameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void Logout(AController* Exiting) override;
};
