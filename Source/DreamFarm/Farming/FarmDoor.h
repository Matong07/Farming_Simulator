#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FarmDoor.generated.h"

class UBoxComponent;
class USceneComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EFarmDoorState : uint8 { Closed, Opening, Open, Closing };

/** The actor origin is the hinge. The leaf extends along local +Y. */
UCLASS()
class DREAMFARM_API AFarmDoor : public AActor
{
	GENERATED_BODY()
public:
	AFarmDoor();
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	UFUNCTION(BlueprintCallable, Category = "Door")
	bool Interact();
	UFUNCTION(BlueprintPure, Category = "Door")
	EFarmDoorState GetDoorState() const { return State; }
	bool CanInteract() const;
	FText GetPrompt() const;
	FVector GetInteractionPoint() const { return GetActorTransform().TransformPosition(FVector(0, Width * 0.5f, Height * 0.5f)); }

protected:
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> Hinge;
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UBoxComponent> LeafCollision;
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UStaticMeshComponent> LeafMesh;
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UStaticMeshComponent> Handle;
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TArray<TObjectPtr<UStaticMeshComponent>> Boards;
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = "10"))
	float Width = 150.0f;
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = "10"))
	float Height = 245.0f;
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = "1"))
	float Thickness = 12.0f;
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = "1", ClampMax = "170"))
	float OpenAngle = 90.0f;
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = "0.1"))
	float MoveDuration = 0.8f;
	UPROPERTY(EditAnywhere, Category = "Door")
	bool bReverseDirection = false;
	UPROPERTY(EditAnywhere, Category = "Door")
	bool bInitiallyOpen = false;

private:
	bool IsPawnInLeaf(float Angle) const;
	void ApplyAngle();
	EFarmDoorState State = EFarmDoorState::Closed;
	float Progress = 0.0f;
};
