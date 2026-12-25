#include "Farming/FarmPlacementComponent.h"
#include "Farming/FarmableArea.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#if ENABLE_DRAW_DEBUG
#include "DrawDebugHelpers.h"
#endif

UFarmPlacementComponent::UFarmPlacementComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UFarmPlacementComponent::BeginPlay()
{
	Super::BeginPlay();
	GetWorld()->GetTimerManager().SetTimer(UpdateTimer, this, &UFarmPlacementComponent::UpdatePlacement, 0.1f, true);
}

void UFarmPlacementComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(UpdateTimer);
	}
	Super::EndPlay(EndPlayReason);
}

void UFarmPlacementComponent::UpdatePlacement()
{
	PlacementResult = EFarmPlacementResult::NoSurface;
	PlacementTransform = FTransform::Identity;
	APawn* Pawn = Cast<APawn>(GetOwner());
	APlayerController* Controller = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	UWorld* World = GetWorld();
	if (!World || !Controller || !Controller->IsLocalController())
	{
		return;
	}
	FVector ViewLocation;
	FRotator ViewRotation;
	Controller->GetPlayerViewPoint(ViewLocation, ViewRotation);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(FarmPlacement), false, Pawn);
	FHitResult Hit;
	if (!World->LineTraceSingleByChannel(Hit, ViewLocation, ViewLocation + ViewRotation.Vector() * (MaxActionDistance + FVector::Distance(ViewLocation, Pawn->GetActorLocation())), ECC_Visibility, Params))
	{
		return;
	}
	PlacementTransform = FTransform(FRotationMatrix::MakeFromZ(Hit.ImpactNormal).Rotator(), Hit.ImpactPoint);
	if (FVector::DistSquared(Pawn->GetActorLocation(), Hit.ImpactPoint) > FMath::Square(MaxActionDistance))
	{
		PlacementResult = EFarmPlacementResult::OutOfRange;
	}
	else
	{
		bool bInArea = false;
		for (TActorIterator<AFarmableArea> It(World); It; ++It)
		{
			if (It->ContainsWorldPoint(Hit.ImpactPoint))
			{
				bInArea = true;
				break;
			}
		}
		if (!bInArea)
		{
			PlacementResult = EFarmPlacementResult::OutsideArea;
		}
		else if (Hit.ImpactNormal.Z < FMath::Cos(FMath::DegreesToRadians(MaxSlopeDegrees)))
		{
			PlacementResult = EFarmPlacementResult::TooSteep;
		}
		else if (World->OverlapBlockingTestByChannel(Hit.ImpactPoint + Hit.ImpactNormal * (PlacementRadius + 2.0f), FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(PlacementRadius), Params))
		{
			PlacementResult = EFarmPlacementResult::Obstructed;
		}
		else
		{
			PlacementResult = EFarmPlacementResult::Valid;
		}
	}
#if ENABLE_DRAW_DEBUG
	if (bDrawDebugPreview)
	{
		DrawDebugBox(World, Hit.ImpactPoint + Hit.ImpactNormal * 2.0f,
			FVector(PlacementRadius * 1.5f, PlacementRadius * .9f, 1.0f), PlacementTransform.GetRotation(),
			PlacementResult == EFarmPlacementResult::Valid ? FColor::Green : FColor::Red, false, 0.11f, 0, 2.0f);
	}
#endif
}
