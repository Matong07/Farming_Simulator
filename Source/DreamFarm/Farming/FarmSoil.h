#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmSoil.generated.h"

class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UInstancedStaticMeshComponent;

/** A freely positioned prepared patch of soil. */
UCLASS()
class DREAMFARM_API AFarmSoil : public AActor
{
	GENERATED_BODY()

public:
	AFarmSoil();
	void SetPatchRadius(float Radius);
	bool Water();
	bool IsWatered() const { return bWatered; }
	bool ContainsPoint(const FVector& Point) const;
	float GetPatchRadius() const { return PatchRadius; }

protected:
	virtual void BeginPlay() override;

private:
	void UpdateAppearance();

	UPROPERTY(VisibleAnywhere, Category = "Soil")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, Category = "Soil")
	TObjectPtr<UInstancedStaticMeshComponent> Clods;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> DryMaterial;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> WetMaterial;

	UPROPERTY(VisibleInstanceOnly, Category = "Soil")
	bool bWatered = false;

	float PatchRadius = 35.0f;
};
