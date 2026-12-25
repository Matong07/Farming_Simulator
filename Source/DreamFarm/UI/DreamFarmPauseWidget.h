// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "DreamFarmPauseWidget.generated.h"

class UButton;
class UTextBlock;

DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnDreamFarmPauseResumeRequested);

/**
 * Minimal C++-constructed Pause Menu widget for DreamFarm.
 * Built via WidgetTree in C++ so UI mode switching can be tested without a separate Widget Blueprint.
 */
UCLASS()
class UDreamFarmPauseWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Broadcast when the user clicks the Resume button */
	UPROPERTY(BlueprintAssignable, Category = "UI|Pause")
	FOnDreamFarmPauseResumeRequested OnResumeRequested;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UButton> ResumeButton;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> TitleText;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> HintText;

	UFUNCTION()
	void HandleResumeClicked();
};
