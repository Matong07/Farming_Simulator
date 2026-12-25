// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

using UnrealBuildTool;

public class DreamFarm : ModuleRules
{
	public DreamFarm(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"StateTreeModule",
			"GameplayStateTreeModule",
			"UMG",
			"Slate",
			"SlateCore"
		});

		PrivateDependencyModuleNames.AddRange(new string[] { });

		PublicIncludePaths.AddRange(new string[] {
			"DreamFarm",
			"DreamFarm/Core",
			"DreamFarm/Player",
			"DreamFarm/UI",
			"DreamFarm/Variant_Platforming",
			"DreamFarm/Variant_Platforming/Animation",
			"DreamFarm/Variant_Combat",
			"DreamFarm/Variant_Combat/AI",
			"DreamFarm/Variant_Combat/Animation",
			"DreamFarm/Variant_Combat/Gameplay",
			"DreamFarm/Variant_Combat/Interfaces",
			"DreamFarm/Variant_Combat/UI",
			"DreamFarm/Variant_SideScrolling",
			"DreamFarm/Variant_SideScrolling/AI",
			"DreamFarm/Variant_SideScrolling/Gameplay",
			"DreamFarm/Variant_SideScrolling/Interfaces",
			"DreamFarm/Variant_SideScrolling/UI"
		});

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
