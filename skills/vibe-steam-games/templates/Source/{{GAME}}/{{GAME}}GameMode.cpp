#include "{{GAME}}GameMode.h"

#include "{{GAME}}.h"

void A{{GAME}}GameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	UE_LOG(LogGame, Display, TEXT("[game] a player joined: %d in all"), GetNumPlayers());
}

void A{{GAME}}GameMode::Logout(AController* Exiting)
{
	Super::Logout(Exiting);
	UE_LOG(LogGame, Display, TEXT("[game] a player left"));
}
