#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "TestDriver.generated.h"

/**
 * Lets a script play the game (tools/local_game.py). Started with -testdir=<folder>, the game runs each <n>.cmd file that
 * appears there as a console command, in order, and deletes it. "test.state <n>" answers in the log with one line of JSON.
 * Give every new feature its own test.* command that goes the way a player's press does, and what it changes a place in
 * test.state. None of it exists in Shipping.
 */
UCLASS()
class UTestDriver : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UTestDriver, STATGROUP_Tickables); }

private:
	float Wait = 0.f;
	bool bSaidReady = false;
};
