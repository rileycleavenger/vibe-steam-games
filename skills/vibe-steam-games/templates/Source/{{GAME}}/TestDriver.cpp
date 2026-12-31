#include "TestDriver.h"

#include "{{GAME}}.h"

#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerState.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

static FString TestDir()
{
	FString Dir;
#if !UE_BUILD_SHIPPING
	FParse::Value(FCommandLine::Get(), TEXT("-testdir="), Dir);
#endif
	return Dir;
}

bool UTestDriver::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && World && World->IsGameWorld() && !TestDir().IsEmpty();
}

void UTestDriver::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	UWorld* World = GetWorld();
	if (!bSaidReady && World->HasBegunPlay())
	{
		bSaidReady = true;
		UE_LOG(LogGame, Display, TEXT("[test] ready on %s, version %s"), *World->GetMapName(), *GameVersion());
	}
	Wait -= DeltaTime;
	if (Wait > 0.f)
	{
		return;
	}
	Wait = 0.2f;
	const FString Dir = TestDir();
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Dir / TEXT("*.cmd")), true, false);
	Files.Sort();
	for (const FString& File : Files)
	{
		FString Command;
		const FString Path = Dir / File;
		if (!FFileHelper::LoadFileToString(Command, *Path) || !IFileManager::Get().Delete(*Path))
		{
			return;  // (the script still has it open: next time)
		}
		Command.TrimStartAndEndInline();
		UE_LOG(LogGame, Display, TEXT("[test] > %s"), *Command);
		GEngine->Exec(World, *Command);
	}
}

#if !UE_BUILD_SHIPPING
static FAutoConsoleCommandWithWorldAndArgs GTestState(
	TEXT("test.state"), TEXT("Logs what this copy of the game sees, as JSON: test.state <number to answer with>"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateStatic([](const TArray<FString>& Args, UWorld* World)
	{
		const AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
		TArray<TSharedPtr<FJsonValue>> Players;
		if (GameState)
		{
			for (const APlayerState* Player : GameState->PlayerArray)
			{
				if (!Player)
				{
					continue;
				}
				const TSharedRef<FJsonObject> P = MakeShared<FJsonObject>();
				P->SetNumberField(TEXT("id"), Player->GetPlayerId());
				P->SetNumberField(TEXT("ping"), FMath::RoundToInt(Player->GetPingInMilliseconds()));
				if (const APawn* Pawn = Player->GetPawn())
				{
					const FVector At = Pawn->GetActorLocation();
					TArray<TSharedPtr<FJsonValue>> Where;
					for (const double V : { At.X, At.Y, At.Z })
					{
						Where.Add(MakeShared<FJsonValueNumber>(FMath::RoundToDouble(V)));
					}
					P->SetArrayField(TEXT("at"), Where);
				}
				Players.Add(MakeShared<FJsonValueObject>(P));
			}
		}
		const TSharedRef<FJsonObject> State = MakeShared<FJsonObject>();
		State->SetStringField(TEXT("role"), World && World->GetNetMode() == NM_Client ? TEXT("client") : TEXT("host"));
		State->SetStringField(TEXT("map"), World ? World->GetMapName() : FString());
		State->SetArrayField(TEXT("players"), Players);
		FString Line;
		FJsonSerializer::Serialize(State, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Line));
		UE_LOG(LogGame, Display, TEXT("[state %s] %s"), Args.Num() ? *Args[0] : TEXT("0"), *Line);
	}));
#endif
