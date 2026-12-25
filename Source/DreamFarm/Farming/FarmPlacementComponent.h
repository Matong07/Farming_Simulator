#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FarmPlacementComponent.generated.h"

UENUM(BlueprintType)
enum class EFarmPlacementResult : uint8
{
	NoSurface,
	OutOfRange,
	OutsideArea,
	TooSteep,
	Obstructed,
	Valid
};

/** Samples the player's view for free-placement previews. */
UCLASS(ClassGroup = (Farming), meta = (BlueprintSpawnableComponent))
class DREAMFARM_API UFarmPlacementComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UFarmPlacementComponent();

	/** Refresh immediately before committing a tool action. */
	void RefreshPlacement() { UpdatePlacement(); }

	float GetPlacementRadius() const { return PlacementRadius; }

	UFUNCTION(BlueprintPure, Category = "Farming|Placement")
	EFarmPlacementResult GetPlacementResult() const { return PlacementResult; }

	UFUNCTION(BlueprintPure, Category = "Farming|Placement")
	FTransform GetPlacementTransform() const { return PlacementTransform; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(EditDefaultsOnly, Category = "Farming|Placement", meta = (ClampMin = "1"))
	float MaxActionDistance = 350.0f;

	UPROPERTY(EditDefaultsOnly, Category = "Farming|Placement", meta = (ClampMin = "0", ClampMax = "89"))
	float MaxSlopeDegrees = 30.0f;

	UPROPERTY(EditDefaultsOnly, Category = "Farming|Placement", meta = (ClampMin = "1"))
	float PlacementRadius = 35.0f;

	UPROPERTY(EditDefaultsOnly, Category = "Farming|Placement")
	bool bDrawDebugPreview = true;

private:
	void UpdatePlacement();
	FTimerHandle UpdateTimer;
	EFarmPlacementResult PlacementResult = EFarmPlacementResult::NoSurface;
	FTransform PlacementTransform = FTransform::Identity;
};
