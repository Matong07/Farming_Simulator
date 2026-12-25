// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#include "Player/DreamFarmPlayerController.h"
#include "Blueprint/UserWidget.h"
#include "Camera/PlayerCameraManager.h"
#include "DreamFarm.h"
#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Player/DreamFarmCharacter.h"
#include "UI/DreamFarmPauseWidget.h"
#include "Widgets/Input/SVirtualJoystick.h"

ADreamFarmPlayerController::ADreamFarmPlayerController()
{
	PauseWidgetClass = UDreamFarmPauseWidget::StaticClass();
}

void ADreamFarmPlayerController::BeginPlay()
{
	Super::BeginPlay();

	if (IsLocalPlayerController())
	{
		ApplyCameraLimits();
		SetDreamFarmInputMode(EDreamFarmInputMode::Gameplay);

		if (ShouldUseTouchControls() && IsValid(MobileControlsWidgetClass))
		{
			MobileControlsWidget = CreateWidget<UUserWidget>(this, MobileControlsWidgetClass);
			if (IsValid(MobileControlsWidget))
			{
				MobileControlsWidget->AddToPlayerScreen(0);
			}
			else
			{
				UE_LOG(LogDreamFarm, Error, TEXT("Could not spawn mobile controls widget."));
			}
		}
	}
}

void ADreamFarmPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (!IsLocalPlayerController())
	{
		return;
	}

	RegisterDefaultMappingContexts();

	if (IsValid(InputComponent) && BoundInputComponent.Get() != InputComponent)
	{
		if (UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(InputComponent))
		{
			BoundInputComponent = InputComponent;

			if (IsValid(PauseAction))
			{
				EnhancedInput->BindAction(PauseAction, ETriggerEvent::Started, this, &ADreamFarmPlayerController::TogglePauseMenu);
			}
		}
	}
}

void ADreamFarmPlayerController::OnUnPossess()
{
	if (ADreamFarmCharacter* FarmChar = Cast<ADreamFarmCharacter>(GetPawn()))
	{
		FarmChar->ResetMovementState();
	}

	Super::OnUnPossess();
}

void ADreamFarmPlayerController::ApplyCameraLimits()
{
	if (IsValid(PlayerCameraManager))
	{
		PlayerCameraManager->ViewPitchMin = CameraPitchMin;
		PlayerCameraManager->ViewPitchMax = CameraPitchMax;
	}
}

void ADreamFarmPlayerController::RegisterDefaultMappingContexts()
{
	ULocalPlayer* LocalPlayer = GetLocalPlayer();
	if (!IsValid(LocalPlayer))
	{
		return;
	}

	UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(LocalPlayer);
	if (!IsValid(Subsystem))
	{
		return;
	}

	for (UInputMappingContext* CurrentContext : DefaultMappingContexts)
	{
		if (IsValid(CurrentContext) && !Subsystem->HasMappingContext(CurrentContext))
		{
			Subsystem->AddMappingContext(CurrentContext, 0);
		}
	}

	if (!ShouldUseTouchControls())
	{
		for (UInputMappingContext* CurrentContext : MobileExcludedMappingContexts)
		{
			if (IsValid(CurrentContext) && !Subsystem->HasMappingContext(CurrentContext))
			{
				Subsystem->AddMappingContext(CurrentContext, 0);
			}
		}
	}
}

bool ADreamFarmPlayerController::ShouldUseTouchControls() const
{
	return SVirtualJoystick::ShouldDisplayTouchInterface() || bForceTouchControls;
}

void ADreamFarmPlayerController::SetPauseWidgetVisible(bool bVisible)
{
	if (!IsLocalPlayerController())
	{
		return;
	}

	if (bVisible)
	{
		if (!IsValid(PauseWidget))
		{
			TSubclassOf<UDreamFarmPauseWidget> WidgetClassToSpawn = IsValid(PauseWidgetClass)
				? PauseWidgetClass
				: TSubclassOf<UDreamFarmPauseWidget>(UDreamFarmPauseWidget::StaticClass());

			PauseWidget = CreateWidget<UDreamFarmPauseWidget>(this, WidgetClassToSpawn);
			if (IsValid(PauseWidget))
			{
				PauseWidget->OnResumeRequested.AddUniqueDynamic(this, &ADreamFarmPlayerController::HandlePauseResumeRequested);
			}
		}

		if (IsValid(PauseWidget) && !PauseWidget->IsInViewport())
		{
			PauseWidget->AddToViewport(100);
		}
	}
	else if (IsValid(PauseWidget) && PauseWidget->IsInViewport())
	{
		PauseWidget->RemoveFromParent();
	}
}

void ADreamFarmPlayerController::HandlePauseResumeRequested()
{
	if (bIsPauseMenuOpen)
	{
		TogglePauseMenu();
	}
}

void ADreamFarmPlayerController::SetDreamFarmInputMode(EDreamFarmInputMode NewMode)
{
	CurrentInputMode = NewMode;

	if (NewMode != EDreamFarmInputMode::Gameplay)
	{
		if (ADreamFarmCharacter* FarmChar = Cast<ADreamFarmCharacter>(GetPawn()))
		{
			FarmChar->ResetMovementState();
		}
	}

	switch (NewMode)
	{
	case EDreamFarmInputMode::Gameplay:
	{
		FInputModeGameOnly GameOnlyMode;
		SetInputMode(GameOnlyMode);
		bShowMouseCursor = false;
		SetIgnoreMoveInput(false);
		SetIgnoreLookInput(false);
		break;
	}
	case EDreamFarmInputMode::UIOnly:
	{
		FInputModeUIOnly UIOnlyMode;
		UIOnlyMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		SetInputMode(UIOnlyMode);
		bShowMouseCursor = true;
		SetIgnoreMoveInput(true);
		SetIgnoreLookInput(true);
		break;
	}
	case EDreamFarmInputMode::GameAndUI:
	{
		FInputModeGameAndUI GameAndUIMode;
		GameAndUIMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		GameAndUIMode.SetHideCursorDuringCapture(false);
		SetInputMode(GameAndUIMode);
		bShowMouseCursor = true;
		SetIgnoreMoveInput(true);
		SetIgnoreLookInput(true);
		break;
	}
	}
}

void ADreamFarmPlayerController::TogglePauseMenu()
{
	bIsPauseMenuOpen = !bIsPauseMenuOpen;
	SetPauseWidgetVisible(bIsPauseMenuOpen);
	SetDreamFarmInputMode(bIsPauseMenuOpen ? EDreamFarmInputMode::GameAndUI : EDreamFarmInputMode::Gameplay);
	OnPauseStateChanged.Broadcast(bIsPauseMenuOpen);
}
