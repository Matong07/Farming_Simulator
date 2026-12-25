#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "FarmToolComponent.generated.h"

class UEnhancedInputComponent;
class UEnhancedInputLocalPlayerSubsystem;
class UInputAction;
class UInputMappingContext;
class AFarmDoor;
class UFarmInteractPrompt;

UENUM(BlueprintType)
enum class EFarmTool : uint8
{
	Hoe,
	WateringCan
};

/** Selects tools and applies them to validated free-placement locations. */
UCLASS(ClassGroup = (Farming))
class DREAMFARM_API UFarmToolComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UFarmToolComponent();
	void BindInput(UEnhancedInputComponent* Input);

	UFUNCTION(BlueprintCallable, Category = "Farming|Tools")
	void SelectTool(EFarmTool Tool);

	UFUNCTION(BlueprintPure, Category = "Farming|Tools")
	EFarmTool GetSelectedTool() const { return SelectedTool; }

	UFUNCTION(BlueprintCallable, Category = "Farming|Tools")
	bool UseTool();

protected:
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void SelectHoe();
	void SelectWateringCan();
	void HandleUse();
	void UpdateInteraction();
	void HandleInteract();
	UPROPERTY(Transient)
	TObjectPtr<UInputAction> InteractAction;
	UPROPERTY(Transient)
	TObjectPtr<UFarmInteractPrompt> Prompt;
	TWeakObjectPtr<AFarmDoor> FocusedDoor;
	FTimerHandle InteractionTimer;

	UPROPERTY(VisibleInstanceOnly, Category = "Farming|Tools")
	EFarmTool SelectedTool = EFarmTool::Hoe;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> ToolContext;
	UPROPERTY(Transient)
	TObjectPtr<UInputAction> HoeAction;
	UPROPERTY(Transient)
	TObjectPtr<UInputAction> WaterAction;
	UPROPERTY(Transient)
	TObjectPtr<UInputAction> UseAction;
	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> InputSubsystem;
	TWeakObjectPtr<UEnhancedInputComponent> BoundInput;
};
