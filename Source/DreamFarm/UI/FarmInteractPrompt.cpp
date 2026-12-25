#include "UI/FarmInteractPrompt.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/TextBlock.h"

TSharedRef<SWidget> UFarmInteractPrompt::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>();
		WidgetTree->RootWidget = Root;
		UBorder* Panel = WidgetTree->ConstructWidget<UBorder>();
		Panel->SetBrushColor(FLinearColor(0.035f, 0.055f, 0.035f, 0.9f));
		Panel->SetPadding(FMargin(18, 8));
		UOverlaySlot* PanelSlot = Root->AddChildToOverlay(Panel);
		PanelSlot->SetHorizontalAlignment(HAlign_Center);
		PanelSlot->SetVerticalAlignment(VAlign_Bottom);
		PanelSlot->SetPadding(FMargin(0, 0, 0, 100));
		Label = WidgetTree->ConstructWidget<UTextBlock>();
		Label->SetColorAndOpacity(FSlateColor(FLinearColor::White));
		FSlateFontInfo Font = Label->GetFont();
		Font.Size = 18;
		Label->SetFont(Font);
		Panel->SetContent(Label);
	}
	return Super::RebuildWidget();
}

void UFarmInteractPrompt::SetPrompt(const FText& Text)
{
	if (Label) Label->SetText(Text);
}
