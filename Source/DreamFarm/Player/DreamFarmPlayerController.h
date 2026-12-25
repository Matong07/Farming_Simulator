// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DreamFarmPlayerController.generated.h"

class UInputMappingContext;
class UInputAction;
class UInputComponent;
class UUserWidget;
class UDreamFarmPauseWidget;

/** Input routing mode for DreamFarm gameplay vs UI */
UENUM(BlueprintType)
enum class EDreamFarmInputMode : uint8
{
	Gameplay UMETA(DisplayName = "Gameplay"),
	UIOnly UMETA(DisplayName = "UI Only"),
	GameAndUI UMETA(DisplayName = "Game And UI")
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnDreamFarmPauseChanged, bool, bIsPaused);

/**
 * PlayerController for DreamFarm.
 * Manages duplicate-safe Enhanced Input mapping registration, camera pitch limits,
 * and clean Gameplay/UI input mode switching with C++ UMG pause menu support.
 */
UCLASS(abstract)
class ADreamFarmPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ADreamFarmPlayerController();

protected:
	/** Input Mapping Contexts active on all platforms */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input|Input Mappings")
	TArray<TObjectPtr<UInputMappingContext>> DefaultMappingContexts;

	/** Input Mapping Contexts excluded when touch controls are active */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input|Input Mappings")
	TArray<TObjectPtr<UInputMappingContext>> MobileExcludedMappingContexts;

	/** Pause / Menu toggle Input Action (ESC / P) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input|Actions")
	TObjectPtr<UInputAction> PauseAction;

	/** Pause widget class (defaults to C++ UDreamFarmPauseWidget if unset) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "UI")
	TSubclassOf<UDreamFarmPauseWidget> PauseWidgetClass;

	/** Mobile controls widget to spawn */
	UPROPERTY(EditAnywhere, Category = "Input|Touch Controls")
	TSubclassOf<UUserWidget> MobileControlsWidgetClass;

	/** Pointer to the mobile controls widget */
	UPROPERTY(Transient)
	TObjectPtr<UUserWidget> MobileControlsWidget;

	/** Pointer to the active pause widget */
	UPROPERTY(Transient)
	TObjectPtr<UDreamFarmPauseWidget> PauseWidget;

	/** If true, the player will use UMG touch controls even if not playing on mobile platforms */
	UPROPERTY(EditAnywhere, Config, Category = "Input|Touch Controls")
	bool bForceTouchControls = false;

	/** Minimum camera pitch angle in degrees (looking down) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "-89.0", ClampMax = "0.0"))
	float CameraPitchMin = -55.0f;

	/** Maximum camera pitch angle in degrees (looking up) */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Camera", meta = (ClampMin = "0.0", ClampMax = "89.0"))
	float CameraPitchMax = 35.0f;

private:
	/** Tracks the InputComponent already bound to avoid duplicate bindings */
	TWeakObjectPtr<UInputComponent> BoundInputComponent;

	/** Current active input mode */
	EDreamFarmInputMode CurrentInputMode = EDreamFarmInputMode::Gameplay;

	/** Whether pause/menu UI state is currently open */
	bool bIsPauseMenuOpen = false;

public:
	/** Broadcast whenever pause/menu state toggles */
	UPROPERTY(BlueprintAssignable, Category = "Input|UI")
	FOnDreamFarmPauseChanged OnPauseStateChanged;

protected:
	/** Gameplay initialization */
	virtual void BeginPlay() override;

	/** Input mapping context and action setup */
	virtual void SetupInputComponent() override;

	/** Cleanup character state before unpossessing */
	virtual void OnUnPossess() override;

	/** Applies camera pitch clamp to PlayerCameraManager */
	void ApplyCameraLimits();

	/** Registers Enhanced Input mapping contexts without duplicating existing ones */
	void RegisterDefaultMappingContexts();

	/** Returns true if the player should use UMG touch controls */
	bool ShouldUseTouchControls() const;

	/** Shows or hides the C++ Pause Widget */
	void SetPauseWidgetVisible(bool bVisible);

	/** Callback from PauseWidget Resume button */
	UFUNCTION()
	void HandlePauseResumeRequested();

public:
	/** Switches between Gameplay, UIOnly, and GameAndUI input modes */
	UFUNCTION(BlueprintCallable, Category = "Input|UI")
	void SetDreamFarmInputMode(EDreamFarmInputMode NewMode);

	/** Toggles pause/menu state and updates input mode accordingly */
	UFUNCTION(BlueprintCallable, Category = "Input|UI")
	void TogglePauseMenu();

	/** Returns the current input mode */
	UFUNCTION(BlueprintPure, Category = "Input|UI")
	EDreamFarmInputMode GetCurrentInputMode() const { return CurrentInputMode; }

	/** Returns true if the pause/menu state is open */
	UFUNCTION(BlueprintPure, Category = "Input|UI")
	bool IsPauseMenuOpen() const { return bIsPauseMenuOpen; }
};
