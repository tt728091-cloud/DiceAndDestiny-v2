package snapshot

import (
	"encoding/json"
	"fmt"
	"sort"

	"diceanddestiny/server/internal/battle/segment"
	"diceanddestiny/server/internal/battle/state"
	"diceanddestiny/server/internal/content"
)

// Battle is the read-only view returned after events have been applied.
// It is safe for presentation or future network clients to render from.
type Battle struct {
	Wounds               []state.Wound            `json:"wounds,omitempty"`
	BlindCheck           map[string]any           `json:"blind_check,omitempty"`
	CurseChoice          *state.CurseWork         `json:"curse_choice,omitempty"`
	CursePreparations    []state.CursePreparation `json:"curse_preparations,omitempty"`
	OffensiveReselection bool                     `json:"offensive_reselection,omitempty"`
	PassHandsOffPriority bool                     `json:"pass_hands_off_priority,omitempty"`
	PresentationStage    string                   `json:"presentation_stage,omitempty"`
	VenomWork            *state.VenomWork         `json:"venom_work,omitempty"`
	BattleID             string                   `json:"battle_id"`
	Status               state.BattleStatus       `json:"status,omitempty"`
	WinnerActorID        string                   `json:"winner_actor_id,omitempty"`
	Segment              segment.Segment          `json:"segment"`
	Round                int                      `json:"round"`
	ViewerActorID        string                   `json:"viewer_actor_id,omitempty"`
	Flow                 *SegmentFlow             `json:"flow,omitempty"`
	Resolution           *Resolution              `json:"resolution,omitempty"`
	Damage               *DamageResolution        `json:"damage,omitempty"`
	Actors               map[string]Actor         `json:"actors,omitempty"`
	OffensiveProposals   []state.PlanningProposal `json:"offensive_proposals,omitempty"`
	DefensiveProposals   []state.PlanningProposal `json:"defensive_proposals,omitempty"`
	Origin               *state.BattleOrigin      `json:"origin,omitempty"`
	CompletedRounds      int                      `json:"completed_rounds,omitempty"`
	Stage                string                   `json:"stage,omitempty"`
	PriorityActorID      string                   `json:"priority_actor_id,omitempty"`
	ReactionPriority     []string                 `json:"reaction_priority,omitempty"`
	UnifiedDefense       bool                     `json:"unified_defense,omitempty"`
	// Simultaneous play: the pinned rule, the current step, who has locked
	// in, the viewer's own secret plays and the most recent reveal.
	SimultaneousPlay   bool                            `json:"simultaneous_play,omitempty"`
	SimultaneousStep   string                          `json:"simultaneous_step,omitempty"`
	LockedIn           []string                        `json:"locked_in,omitempty"`
	SecretPlays        []state.RevealedPlay            `json:"secret_plays,omitempty"`
	RevealedPlays      []state.RevealedPlay            `json:"revealed_plays,omitempty"`
	SettledSources     []state.SettledDamageSource     `json:"damage_sources,omitempty"`
	DefenseHistory     map[string]state.SettledDefense `json:"defense_history,omitempty"`
	DefensePlans       map[string]state.SettledDefense `json:"defense_plans,omitempty"`
	SettledDefenses    map[string]state.SettledDefense `json:"defense_selections,omitempty"`
	SettledEffectRolls []state.SettledEffectRoll       `json:"effect_rolls,omitempty"`
	SettledDamage      *state.SettledDamageBatch       `json:"settled_damage,omitempty"`
	ContentCatalog     *ContentCatalog                 `json:"content_catalog,omitempty"`
	// Tactics is a tactics battle's grid as this viewer may see it.
	Tactics *TacticsView `json:"tactics,omitempty"`
}

// ContentCatalog publishes the same pinned immutable definitions used by the
// authority. It intentionally omits combatant AI policy and other hidden setup
// data while giving clients enough information to render and submit generic
// content without ID-specific code.
type ContentCatalog struct {
	Symbols   map[string]content.SymbolDefinition        `json:"symbols"`
	Dice      map[string]content.BattleDieDefinition     `json:"dice"`
	Cards     map[string]content.BattleCardDefinition    `json:"cards"`
	Abilities map[string]content.BattleAbilityDefinition `json:"abilities"`
	Statuses  map[string]content.BattleStatusDefinition  `json:"statuses"`
}

type Actor struct {
	OwnedDice               []state.OwnedDie               `json:"owned_dice,omitempty"`
	TeamID                  string                         `json:"team_id,omitempty"`
	CardUses                map[string]int                 `json:"card_uses,omitempty"`
	ConfiguredAbilityDamage map[string]int                 `json:"configured_ability_damage,omitempty"`
	NeedlefangDamageBonus   int                            `json:"needlefang_damage_bonus,omitempty"`
	DefinitionID            string                         `json:"definition_id,omitempty"`
	Controller              state.ControllerType           `json:"controller,omitempty"`
	Character               *CharacterMetadata             `json:"character,omitempty"`
	EnergyPoints            int                            `json:"energy_points"`
	MaxEnergyPoints         int                            `json:"max_energy_points,omitempty"`
	MaxHandSize             int                            `json:"max_hand_size,omitempty"`
	MaxHealth               int                            `json:"max_health,omitempty"`
	CurrentHealth           int                            `json:"current_health,omitempty"`
	HealthCardCount         *int                           `json:"health_card_count,omitempty"`
	Decklist                []state.DecklistEntry          `json:"decklist,omitempty"`
	Hand                    []string                       `json:"hand,omitempty"`
	DeckComposition         map[string]int                 `json:"deck_composition,omitempty"`
	DiscardComposition      map[string]int                 `json:"discard_composition,omitempty"`
	RemovedComposition      map[string]int                 `json:"removed_composition,omitempty"`
	HandCount               int                            `json:"hand_count"`
	DeckCount               int                            `json:"deck_count"`
	DiscardCount            int                            `json:"discard_count"`
	RemovedCount            int                            `json:"removed_count"`
	DiceLoadout             []state.DiceLoadoutEntry       `json:"dice_loadout,omitempty"`
	DiceCount               int                            `json:"dice_count,omitempty"`
	AbilityIDs              []string                       `json:"abilities,omitempty"`
	AbilityCount            int                            `json:"ability_count,omitempty"`
	Statuses                []state.StatusState            `json:"statuses,omitempty"`
	Tokens                  []state.TokenState             `json:"tokens,omitempty"`
	RollPreferences         *state.RollPreferences         `json:"roll_preferences,omitempty"`
	Dice                    *DiceRollState                 `json:"dice,omitempty"`
	DefeatState             state.ActorDefeatState         `json:"defeat_state,omitempty"`
	CardInstances           map[string]state.CardInstance  `json:"card_instances,omitempty"`
	OffensiveAbilities      []string                       `json:"offensive_abilities,omitempty"`
	DefensiveAbilities      []string                       `json:"defensive_abilities,omitempty"`
	RollHistory             []state.RollBatch              `json:"roll_history,omitempty"`
	QualifiedAbilities      []string                       `json:"qualified_abilities,omitempty"`
	SelectedAbility         string                         `json:"selected_ability,omitempty"`
	SelectedTier            string                         `json:"selected_tier,omitempty"`
	SelectedTargets         []string                       `json:"selected_targets,omitempty"`
	OffensiveOutcome        map[string]any                 `json:"offensive_outcome,omitempty"`
	AbilityModifiers        []state.RuntimeAbilityModifier `json:"ability_modifiers,omitempty"`
	CurrentForm             string                         `json:"current_form,omitempty"`
	PassiveAbilities        []string                       `json:"passive_abilities,omitempty"`
}

type CharacterMetadata struct {
	ID    string `json:"id"`
	Name  string `json:"name"`
	Class string `json:"class"`
}

type SegmentFlow struct {
	Segment      segment.Segment          `json:"segment"`
	Round        int                      `json:"round"`
	Entered      bool                     `json:"entered"`
	ExitStarted  bool                     `json:"exit_started,omitempty"`
	Stage        string                   `json:"stage,omitempty"`
	Iteration    int                      `json:"iteration"`
	Actors       map[string]ActorProgress `json:"actors,omitempty"`
	PendingInput map[string]PendingInput  `json:"pending_input,omitempty"`
}

type ActorProgress struct {
	Status     state.ActorProgressStatus `json:"status"`
	ReasonCode string                    `json:"reason_code,omitempty"`
}

type PendingInput struct {
	ID              string          `json:"id"`
	ActorID         string          `json:"actor_id"`
	Segment         segment.Segment `json:"segment"`
	Phase           state.FlowPhase `json:"phase,omitempty"`
	Stage           string          `json:"stage"`
	Iteration       int             `json:"iteration"`
	WindowID        string          `json:"window_id,omitempty"`
	ReactionRound   int             `json:"reaction_round,omitempty"`
	PlanningCycle   int             `json:"planning_cycle,omitempty"`
	InputType       string          `json:"input_type"`
	SourceType      string          `json:"source_type,omitempty"`
	SourceID        string          `json:"source_id,omitempty"`
	AllowedCommands []string        `json:"allowed_commands"`
}

type Resolution struct {
	ID           string                     `json:"id"`
	Origin       state.ResolutionCheckpoint `json:"origin"`
	Stage        state.ResolutionStage      `json:"stage"`
	Batch        *state.ProposalBatch       `json:"batch,omitempty"`
	ActiveWindow *InteractionWindow         `json:"active_window,omitempty"`
	Planning     *Planning                  `json:"planning,omitempty"`
}

type DamageResolution struct {
	ID                  string                            `json:"id"`
	Stage               state.DamageResolutionStage       `json:"stage"`
	Revision            int                               `json:"revision"`
	PendingTotals       []state.AccumulatedDamageProposal `json:"pending_totals,omitempty"`
	RevealedCards       []state.ProposedCardRemoval       `json:"revealed_cards,omitempty"`
	ActiveInteractionID string                            `json:"active_interaction_window_id,omitempty"`
}

type Planning struct {
	Segment segment.Segment          `json:"segment"`
	Cycle   int                      `json:"cycle"`
	Actors  map[string]PlanningActor `json:"actors"`
}

type PlanningActor struct {
	Participation     state.ActorProgressStatus     `json:"participation"`
	ReasonCode        string                        `json:"reason_code,omitempty"`
	LockedIn          bool                          `json:"locked_in"`
	Current           *state.PlanningCommitmentData `json:"current,omitempty"`
	Revealed          *state.PlanningCommitmentData `json:"revealed,omitempty"`
	EligibleTargetIDs []string                      `json:"eligible_target_ids,omitempty"`
}

type InteractionWindow struct {
	ID                  string                                  `json:"id"`
	Opened              bool                                    `json:"opened"`
	Purpose             state.InteractionPurpose                `json:"purpose"`
	Source              state.SourceReference                   `json:"source"`
	EligibleActors      []string                                `json:"eligible_actors"`
	RequiredActors      []string                                `json:"required_actors"`
	ActorProgress       map[string]state.InteractionActorStatus `json:"actor_progress"`
	AllowedCommands     []string                                `json:"allowed_commands"`
	HiddenCommitments   bool                                    `json:"hidden_commitments"`
	RevealStatus        state.RevealStatus                      `json:"reveal_status"`
	PassAllowed         bool                                    `json:"pass_allowed"`
	Commitments         map[string]state.InteractionCommitment  `json:"commitments,omitempty"`
	ReactionRound       int                                     `json:"reaction_round"`
	ChainDepth          int                                     `json:"chain_depth"`
	SuspendedCheckpoint state.ResolutionCheckpoint              `json:"suspended_checkpoint"`
}

type DiceRollState struct {
	RequestID      string               `json:"request_id"`
	Segment        segment.Segment      `json:"segment"`
	Pool           state.RollPool       `json:"pool"`
	SourceType     state.RollSourceType `json:"source_type"`
	SourceID       string               `json:"source_id"`
	Dice           []state.RolledDie    `json:"dice"`
	KeptIndices    []int                `json:"kept_indices,omitempty"`
	RollsUsed      int                  `json:"rolls_used"`
	MaxRolls       int                  `json:"max_rolls"`
	RollsRemaining int                  `json:"rolls_remaining"`
	Combinations   []string             `json:"combinations,omitempty"`
	SymbolCounts   map[string]int       `json:"symbol_counts,omitempty"`
	Complete       bool                 `json:"complete,omitempty"`
	// ChooseCount is how many dice the actor must choose to keep after a
	// bonus first roll (an Ambush); zero otherwise.
	ChooseCount int `json:"choose_count,omitempty"`
}

// FromBattle copies authoritative battle state into the public snapshot shape.
// Do not expose mutable state structs directly across the authority boundary.
func FromBattle(battle state.Battle) Battle {
	return FromBattleForViewer(battle, "")
}

// FromBattleForViewer copies authoritative battle state into a viewer-safe
// snapshot. Only the viewer actor receives hidden hand card IDs; all other
// actors expose counts only.
func FromBattleForViewer(battle state.Battle, viewerActorID string) Battle {
	return fromBattleForViewer(battle, viewerActorID, true)
}

// FromBattleForViewerWithoutContentCatalog builds the identical viewer-safe
// battle view while omitting the immutable public content catalog. This is for
// transports that pin content out of band and already omit the catalog from
// every response; gameplay and production authority snapshots retain it.
func FromBattleForViewerWithoutContentCatalog(battle state.Battle, viewerActorID string) Battle {
	return fromBattleForViewer(battle, viewerActorID, false)
}

func fromBattleForViewer(battle state.Battle, viewerActorID string, includeContentCatalog bool) Battle {
	actors := make(map[string]Actor, len(battle.Actors))
	for id, actor := range battle.Actors {
		cards := actor.Cards
		energyPoints := actor.Resources.EnergyPoints
		if energyPoints == 0 && actor.EnergyPoints != 0 {
			energyPoints = actor.EnergyPoints
		}
		snapshotActor := Actor{
			DefinitionID:    actor.DefinitionID,
			TeamID:          actor.TeamID,
			Controller:      actor.Controller,
			Character:       characterSnapshot(actor.Character),
			EnergyPoints:    energyPoints,
			MaxEnergyPoints: actor.Resources.MaxEnergyPoints,
			MaxHandSize:     actor.Resources.MaxHandSize,
			MaxHealth:       actor.Health.MaxHealth,
			HandCount:       len(cards.Hand),
			DeckCount:       len(cards.Deck),
			DiscardCount:    len(cards.Discard),
			RemovedCount:    len(cards.Removed),
			DiceCount:       diceCount(actor.DiceLoadout),
			AbilityCount:    len(actor.AbilityIDs),
			Statuses:        copyStatuses(actor.Statuses),
			Tokens:          copyTokens(actor.Tokens),
			DefeatState:     actor.DefeatState,
		}
		if actor.Health.Model != "" || actor.Health.MaxHealth != 0 {
			currentHealth := actor.CurrentHealth()
			snapshotActor.CurrentHealth = currentHealth
			snapshotActor.HealthCardCount = &currentHealth
		}
		if actor.Dice.CurrentRoll != nil && diceVisibleToViewer(battle, id, viewerActorID) {
			snapshotActor.Dice = diceRollStateSnapshot(actor.Dice.CurrentRoll)
		}
		if id == viewerActorID {
			snapshotActor.Hand = append([]string(nil), cards.Hand...)
			snapshotActor.Decklist = copyDecklist(actor.Decklist)
			snapshotActor.DiceLoadout = copyDiceLoadout(actor.DiceLoadout)
			snapshotActor.AbilityIDs = copyStrings(actor.AbilityIDs)
			if actor.RollPreferences != (state.RollPreferences{}) {
				preferences := actor.RollPreferences
				snapshotActor.RollPreferences = &preferences
			}
		}
		if battle.Settled != nil {
			runtime := battle.Settled.Actors[id]
			snapshotActor.OffensiveAbilities = copyStrings(runtime.OffensiveAbilityIDs)
			snapshotActor.DefensiveAbilities = copyStrings(runtime.DefensiveAbilityIDs)
			snapshotActor.AbilityModifiers = append([]state.RuntimeAbilityModifier(nil), runtime.AbilityModifiers...)
			if id != viewerActorID && state.SettledPlanningPrivate(battle) {
				if public, ok := battle.Settled.PlanningPublic[id]; ok {
					snapshotActor.EnergyPoints = public.EnergyPoints
					snapshotActor.HandCount = public.HandCount
					snapshotActor.DeckCount = public.DeckCount
					snapshotActor.DiscardCount = public.DiscardCount
					snapshotActor.RemovedCount = public.RemovedCount
					snapshotActor.AbilityModifiers = append([]state.RuntimeAbilityModifier(nil), public.AbilityModifiers...)
				}
			}
			// Secret simultaneous steps: other participants see the state the
			// step started with, until the reveal.
			if id != viewerActorID {
				if public, ok := simultaneousPublic(battle, id); ok {
					snapshotActor.EnergyPoints = public.EnergyPoints
					snapshotActor.HandCount = public.HandCount
					snapshotActor.DeckCount = public.DeckCount
					snapshotActor.DiscardCount = public.DiscardCount
					snapshotActor.RemovedCount = public.RemovedCount
					snapshotActor.Statuses = copyStatuses(public.Statuses)
					snapshotActor.AbilityModifiers = append([]state.RuntimeAbilityModifier(nil), public.AbilityModifiers...)
					// Only a secret sacrifice changes health; it shows at the reveal.
					if snapshotActor.HealthCardCount != nil {
						health := *snapshotActor.HealthCardCount + len(cards.Removed) - public.RemovedCount
						snapshotActor.CurrentHealth = health
						snapshotActor.HealthCardCount = &health
					}
				}
			}
			if id == viewerActorID {
				snapshotActor.CardUses = map[string]int{}
				for key, value := range runtime.CardUses {
					snapshotActor.CardUses[key] = value
				}
				if battle.Settled.Venom != nil && battle.Settled.Venom.Cards[id+":venom_lens"] != "" {
					if catalog := settledContentCatalog(battle); catalog != nil {
						card := catalog.Cards[battle.Settled.Venom.Cards[id+":venom_lens"]]
						for _, status := range actor.Statuses {
							if status.DefinitionID == content.MechanicStatusDefinitionID(card) && status.Stacks > 0 {
								ability := content.MechanicString(card, "ability_id")
								bonus := content.MechanicInt(card, "damage")
								snapshotActor.ConfiguredAbilityDamage = map[string]int{ability: bonus}
								if ability == "needlefang" {
									snapshotActor.NeedlefangDamageBonus = bonus
								}
							}
						}
					}
				}
				if battle.Settled.Venom != nil && battle.Settled.Venom.Used["battle:lens:"+id] {
					snapshotActor.NeedlefangDamageBonus = 1
				}
				snapshotActor.DeckComposition = cardComposition(cards.Deck, runtime.CardInstances)
				snapshotActor.DiscardComposition = cardComposition(cards.Discard, runtime.CardInstances)
				snapshotActor.RemovedComposition = cardComposition(cards.Removed, runtime.CardInstances)
				if snapshotActor.Dice == nil && (runtime.MaxRolls > 0 || len(runtime.FinalDice) > 0) {
					snapshotActor.Dice = &DiceRollState{
						RequestID:      fmt.Sprintf("settled-r%d-%s", battle.Segment.Round, id),
						Segment:        battle.Segment.Current,
						Pool:           state.RollPoolOffensive,
						SourceType:     state.RollSourceSystem,
						Dice:           copyRolledDice(runtime.FinalDice),
						KeptIndices:    append([]int(nil), runtime.KeptIndices...),
						RollsUsed:      runtime.RollsUsed,
						MaxRolls:       runtime.MaxRolls,
						RollsRemaining: max(runtime.MaxRolls-runtime.RollsUsed, 0),
						SymbolCounts:   rolledSymbolCounts(runtime.FinalDice),
						Complete:       runtime.PlanningCommitted || runtime.RollsUsed >= runtime.MaxRolls,
						ChooseCount:    runtime.AmbushChoose,
					}
				}
				snapshotActor.CardInstances = make(map[string]state.CardInstance, len(runtime.CardInstances))
				for instanceID, instance := range runtime.CardInstances {
					snapshotActor.CardInstances[instanceID] = instance
				}
				snapshotActor.RollHistory = append([]state.RollBatch(nil), runtime.RollHistory...)
				snapshotActor.QualifiedAbilities = copyStrings(runtime.QualifiedAbilityIDs)
				snapshotActor.SelectedAbility = runtime.SelectedAbilityID
				snapshotActor.SelectedTier = runtime.SelectedTierID
				snapshotActor.SelectedTargets = copyStrings(runtime.SelectedTargetIDs)
			} else if !state.SettledPlanningPrivate(battle) {
				if snapshotActor.Dice == nil && len(runtime.FinalDice) > 0 {
					snapshotActor.Dice = &DiceRollState{
						RequestID:      fmt.Sprintf("settled-r%d-%s", battle.Segment.Round, id),
						Segment:        battle.Segment.Current,
						Pool:           state.RollPoolOffensive,
						SourceType:     state.RollSourceSystem,
						Dice:           copyRolledDice(runtime.FinalDice),
						RollsUsed:      runtime.RollsUsed,
						MaxRolls:       runtime.MaxRolls,
						RollsRemaining: max(runtime.MaxRolls-runtime.RollsUsed, 0),
						SymbolCounts:   rolledSymbolCounts(runtime.FinalDice),
						Complete:       true,
					}
				}
				snapshotActor.RollHistory = append([]state.RollBatch(nil), runtime.RollHistory...)
				snapshotActor.SelectedAbility = runtime.SelectedAbilityID
				snapshotActor.SelectedTargets = copyStrings(runtime.SelectedTargetIDs)
			}
		}
		if battle.Settled != nil && battle.Settled.Curse != nil {
			for _, die := range battle.Settled.Curse.Dice[id] {
				d := die
				d.CursedFaces = append([]int(nil), die.CursedFaces...)
				snapshotActor.OwnedDice = append(snapshotActor.OwnedDice, d)
			}
		}
		actors[id] = snapshotActor
	}
	if len(actors) == 0 {
		actors = nil
	}

	result := Battle{
		BattleID:           battle.ID,
		Status:             battle.Status,
		WinnerActorID:      battle.WinnerActorID,
		Segment:            battle.Segment.Current,
		Round:              battle.Segment.Round,
		ViewerActorID:      viewerActorID,
		Flow:               flowSnapshot(battle, viewerActorID),
		Resolution:         resolutionSnapshot(battle, viewerActorID),
		Damage:             damageSnapshot(battle),
		Actors:             actors,
		OffensiveProposals: planningProposalsForViewer(battle.OffensiveProposals, viewerActorID),
		DefensiveProposals: planningProposalsForViewer(battle.DefensiveProposals, viewerActorID),
		Origin:             originSnapshot(battle.Origin),
	}
	// Committed losses are public during combat for the wound health-bar hover.
	// Pending reservations and prevented cards never enter this ledger.
	result.Wounds = woundsForViewer(battle, viewerActorID)
	if battle.Settled != nil && battle.Settled.SimultaneousPlay {
		result.SimultaneousPlay = true
		if sim := battle.Settled.Simultaneous; sim != nil {
			result.SimultaneousStep = sim.Step
			result.LockedIn = []string{}
			for id, locked := range sim.Locked {
				if locked {
					result.LockedIn = append(result.LockedIn, id)
				}
			}
			sort.Strings(result.LockedIn)
			result.SecretPlays = []state.RevealedPlay{}
			for _, play := range sim.Queue {
				if play.ActorID == viewerActorID {
					// "pending" waits in hand for the reveal; "secret" already
					// resolved privately (draws, energy) and is only hidden.
					outcome := "pending"
					if play.Immediate {
						outcome = "secret"
					}
					result.SecretPlays = append(result.SecretPlays, state.RevealedPlay{Sequence: play.Sequence, Step: play.Step, ActorID: play.ActorID, CardID: play.CardID, CardDefinitionID: play.CardDefinitionID, Targets: append([]string(nil), play.Targets...), Outcome: outcome})
				}
			}
			result.RevealedPlays = append([]state.RevealedPlay{}, sim.Revealed...)
		}
	}
	if battle.Settled != nil && battle.Settled.PendingBlind != nil {
		p := battle.Settled.PendingBlind
		result.BlindCheck = map[string]any{"actor_id": p.ActorID, "status_id": p.StatusID, "die_id": p.DieID, "face": p.Face, "ability_id": battle.Settled.Actors[p.ActorID].SelectedAbilityID}
	}
	if battle.Settled != nil && battle.Settled.Venom != nil && battle.Settled.Venom.Active != nil {
		work := *battle.Settled.Venom.Active
		work.Rolls = nil
		result.VenomWork = &work
		if work.Kind == "application" && battle.Settled.Venom.Resume != nil {
			result.PresentationStage = battle.Settled.Venom.Resume.Stage
		}
	}
	if battle.Settled != nil && battle.Settled.Curse != nil {
		c := battle.Settled.Curse
		result.CursePreparations = append([]state.CursePreparation(nil), c.Preparations...)
		if c.Active != nil {
			w := *c.Active
			w.Options = append([]string(nil), w.Options...)
			result.CurseChoice = &w
		}
	}
	if includeContentCatalog {
		result.ContentCatalog = settledContentCatalog(battle)
	}
	result.Tactics = tacticsView(battle, viewerActorID)
	if battle.Settled != nil {
		result.CompletedRounds = battle.Settled.CompletedRounds
		result.Stage = battle.Settled.Stage
		result.OffensiveReselection = battle.Settled.ReactionReplanning
		if battle.Settled.Window != nil && battle.Settled.Window.RequiredActorID != "" {
			result.PriorityActorID = battle.Settled.Window.RequiredActorID
			result.ReactionPriority = copyStrings(battle.Settled.Window.PriorityActorIDs)
			window := battle.Settled.Window
			// Public response progress only: no opponent hand or legal-card information.
			switch window.Stage {
			case "offensive_reaction", "defense_reaction", "damage_reaction", "status_damage_reaction", "status_roll_reaction", "venom_status_reaction":
				if window.RequiredActorID == viewerActorID {
					for _, id := range window.PriorityActorIDs {
						if id != viewerActorID && !window.Passes[id] {
							result.PassHandsOffPriority = true
						}
					}
				}
			}
		}
		result.DefensePlans = map[string]state.SettledDefense{}
		// Simultaneous Defense Before: plans, defenses and prevention are the
		// viewer's own; everyone else's incoming attacks show as the step began
		// until the reveal.
		var publicDamage *state.SettledDamageBatch
		if battle.Settled.SimultaneousPlay && battle.Settled.Simultaneous != nil && battle.Settled.Simultaneous.Step == state.SimultaneousDefenseBefore {
			publicDamage = battle.Settled.Simultaneous.PublicDamage
			if publicDamage == nil {
				publicDamage = &state.SettledDamageBatch{}
			}
		}
		for id, plan := range battle.Settled.DefensePlans {
			if plan.ActorID == viewerActorID {
				plan.RolledFaces = append([]int(nil), plan.RolledFaces...)
				result.DefensePlans[id] = plan
			}
		}
		result.DefenseHistory = make(map[string]state.SettledDefense, len(battle.Settled.DefenseHistory))
		for id, defense := range battle.Settled.DefenseHistory {
			if publicDamage != nil && defense.ActorID != viewerActorID {
				continue
			}
			defense.RolledFaces = append([]int(nil), defense.RolledFaces...)
			result.DefenseHistory[id] = defense
		}
		result.UnifiedDefense = battle.Settled.UnifiedDefense
		result.SettledSources = viewerSources(battle.Settled.OffensiveSources, publicDamage, viewerActorID)
		if battle.Segment.Current == segment.Defensive && (battle.Settled.Stage == "defense_reaction" || result.PresentationStage == "defense_reaction") {
			result.SettledDefenses = make(map[string]state.SettledDefense, len(battle.Settled.DefenseSelections))
			for actorID, defense := range battle.Settled.DefenseSelections {
				result.SettledDefenses[actorID] = defense
			}
		} else if battle.Segment.Current == segment.Defensive && battle.Settled.Stage == "defense_roll" {
			if defense, exists := battle.Settled.DefenseSelections[viewerActorID]; exists {
				result.SettledDefenses = map[string]state.SettledDefense{viewerActorID: defense}
			}
		}
		if battle.Settled.PendingDamage != nil {
			damage := *battle.Settled.PendingDamage
			damage.Sources = viewerSources(battle.Settled.PendingDamage.Sources, publicDamage, viewerActorID)
			damage.Removals = nil
			for _, r := range battle.Settled.PendingDamage.Removals {
				if publicDamage == nil || r.TargetActorID == viewerActorID {
					damage.Removals = append(damage.Removals, r)
				}
			}
			if publicDamage != nil {
				damage.Overage = map[string]int{}
				for id, n := range battle.Settled.PendingDamage.Overage {
					if id == viewerActorID {
						damage.Overage[id] = n
					}
				}
				for id, n := range publicDamage.Overage {
					if id != viewerActorID {
						damage.Overage[id] = n
					}
				}
				for _, r := range publicDamage.Removals {
					if r.TargetActorID != viewerActorID {
						damage.Removals = append(damage.Removals, r)
					}
				}
			}
			result.SettledDamage = &damage
		}
		// Provoke can interrupt Offensive or Defensive with the same status-roll
		// windows. Visibility follows the roll stage, not the parent segment.
		if battle.Settled.TriggerBatch != nil {
			switch battle.Settled.Stage {
			case "status_roll":
				for _, roll := range battle.Settled.TriggerBatch.Rolls {
					if roll.ActorID == viewerActorID {
						hidden := roll
						hidden.Die.Face = 0
						hidden.Die.Value = 0
						hidden.Die.Symbols = nil
						result.SettledEffectRolls = append(result.SettledEffectRolls, hidden)
					}
				}
			case "status_roll_reaction":
				result.SettledEffectRolls = append([]state.SettledEffectRoll(nil), battle.Settled.TriggerBatch.Rolls...)
			}
		}
	}
	return result
}

// viewerSources shows the viewer's own incoming attacks as they are and the
// others' as Defense Before began (public), when public is set.
func viewerSources(sources []state.SettledDamageSource, public *state.SettledDamageBatch, viewerActorID string) []state.SettledDamageSource {
	out := append([]state.SettledDamageSource(nil), sources...)
	if public == nil {
		return out
	}
	for i, source := range out {
		if source.TargetActorID == viewerActorID {
			continue
		}
		for _, p := range public.Sources {
			if p.ID == source.ID {
				out[i] = p
				break
			}
		}
	}
	return out
}

// simultaneousPublic is an actor's step-start state during a secret
// simultaneous step.
func simultaneousPublic(battle state.Battle, actorID string) (state.SimultaneousPublic, bool) {
	if battle.Settled == nil || !battle.Settled.SimultaneousPlay || battle.Settled.Simultaneous == nil {
		return state.SimultaneousPublic{}, false
	}
	sim := battle.Settled.Simultaneous
	switch sim.Step {
	case state.SimultaneousOffenseBefore, state.SimultaneousOffenseRolling, state.SimultaneousDefenseBefore:
	default:
		return state.SimultaneousPublic{}, false
	}
	public, ok := sim.Public[actorID]
	return public, ok
}

// woundsForViewer is the ledger as one viewer may see it. During a secret step
// everybody else's wounds stay as the step began: a heal or a sacrifice made
// in secret shows only at the reveal.
func woundsForViewer(battle state.Battle, viewerActorID string) []state.Wound {
	secret := secretWoundIDs(battle)
	var before []state.Wound
	frozen := map[string]bool{}
	ids := make([]string, 0, len(battle.Actors))
	for id := range battle.Actors {
		ids = append(ids, id)
	}
	sort.Strings(ids)
	for _, id := range ids {
		if public, ok := simultaneousPublic(battle, id); ok && id != viewerActorID && len(public.Wounds) > 0 {
			before = append(before, public.Wounds...)
			frozen[id] = true
		}
	}
	var shown []state.Wound
	for _, wound := range battle.Wounds {
		if frozen[wound.TargetActorID] || secret[wound.ID] && wound.TargetActorID != viewerActorID {
			continue
		}
		shown = append(shown, wound)
	}
	return state.CloneWounds(append(shown, before...))
}

func secretWoundIDs(battle state.Battle) map[string]bool {
	if battle.Settled == nil || battle.Settled.Simultaneous == nil || len(battle.Settled.Simultaneous.SecretWounds) == 0 {
		return nil
	}
	ids := map[string]bool{}
	for _, id := range battle.Settled.Simultaneous.SecretWounds {
		ids[id] = true
	}
	return ids
}

func rolledSymbolCounts(dice []state.RolledDie) map[string]int {
	if len(dice) == 0 {
		return nil
	}
	result := map[string]int{}
	for _, die := range dice {
		for _, symbol := range die.Symbols {
			result[symbol]++
		}
	}
	return result
}

func settledContentCatalog(battle state.Battle) *ContentCatalog {
	if battle.Settled == nil || len(battle.SettledCatalog) == 0 {
		return nil
	}
	var library content.BattleLibrary
	if err := json.Unmarshal(battle.SettledCatalog, &library); err != nil {
		return nil
	}
	return &ContentCatalog{Symbols: library.Symbols, Dice: library.Dice, Cards: library.Cards, Abilities: library.Abilities, Statuses: library.Statuses}
}

func originSnapshot(origin state.BattleOrigin) *state.BattleOrigin {
	if origin.Kind != state.BattleOriginScenario {
		return nil
	}
	copied := origin
	return &copied
}

func damageSnapshot(battle state.Battle) *DamageResolution {
	if battle.DamageResolution == nil {
		return nil
	}
	damage := battle.DamageResolution
	snapshot := &DamageResolution{
		ID:       damage.ID,
		Stage:    damage.Stage,
		Revision: damage.Revision,
	}
	snapshot.PendingTotals = append(
		[]state.AccumulatedDamageProposal(nil),
		damage.AccumulatedProposals...,
	)
	for i := range snapshot.PendingTotals {
		snapshot.PendingTotals[i].SourceProposalIDs = copyStrings(
			damage.AccumulatedProposals[i].SourceProposalIDs,
		)
	}
	for _, card := range damage.CardProposals {
		if !card.Accepted || !card.Revealed {
			continue
		}
		card.DamageProposalIDs = copyStrings(card.DamageProposalIDs)
		card.SourceActorIDs = copyStrings(card.SourceActorIDs)
		snapshot.RevealedCards = append(snapshot.RevealedCards, card)
	}
	if battle.ActiveResolutionID == damage.ReactionResolutionID {
		if resolution, ok := battle.Resolutions[battle.ActiveResolutionID]; ok {
			snapshot.ActiveInteractionID = resolution.ActiveWindowID
		}
	}
	return snapshot
}

func characterSnapshot(value state.CharacterMetadata) *CharacterMetadata {
	if value == (state.CharacterMetadata{}) {
		return nil
	}
	return &CharacterMetadata{ID: value.ID, Name: value.Name, Class: value.Class}
}

func diceCount(loadout []state.DiceLoadoutEntry) int {
	total := 0
	for _, entry := range loadout {
		total += entry.Count
	}
	return total
}

func copyDecklist(values []state.DecklistEntry) []state.DecklistEntry {
	return append([]state.DecklistEntry(nil), values...)
}

func cardComposition(instanceIDs []string, instances map[string]state.CardInstance) map[string]int {
	result := make(map[string]int)
	for _, instanceID := range instanceIDs {
		definitionID := instances[instanceID].DefinitionID
		if definitionID != "" {
			result[definitionID]++
		}
	}
	if len(result) == 0 {
		return nil
	}
	return result
}

func copyDiceLoadout(values []state.DiceLoadoutEntry) []state.DiceLoadoutEntry {
	return append([]state.DiceLoadoutEntry(nil), values...)
}

func copyStatuses(values []state.StatusState) []state.StatusState {
	return append([]state.StatusState(nil), values...)
}

func copyTokens(values []state.TokenState) []state.TokenState {
	return append([]state.TokenState(nil), values...)
}

func PendingInputForViewer(battle state.Battle, viewerActorID string) map[string]PendingInput {
	pending, ok := battle.Flow.PendingInput[viewerActorID]
	if !ok {
		return nil
	}
	return map[string]PendingInput{
		viewerActorID: pendingInputSnapshot(pending),
	}
}

func flowSnapshot(battle state.Battle, viewerActorID string) *SegmentFlow {
	if battle.Flow.Segment == "" {
		return nil
	}
	actors := make(map[string]ActorProgress, len(battle.Flow.Actors))
	for actorID, actor := range battle.Flow.Actors {
		actors[actorID] = ActorProgress{
			Status:     actor.Status,
			ReasonCode: actor.ReasonCode,
		}
	}
	if len(actors) == 0 {
		actors = nil
	}
	return &SegmentFlow{
		Segment:      battle.Flow.Segment,
		Round:        battle.Flow.Round,
		Entered:      battle.Flow.Entered,
		ExitStarted:  battle.Flow.ExitStarted,
		Stage:        battle.Flow.Stage,
		Iteration:    battle.Flow.Iteration,
		Actors:       actors,
		PendingInput: PendingInputForViewer(battle, viewerActorID),
	}
}

func pendingInputSnapshot(pending state.PendingInput) PendingInput {
	allowed := make([]string, len(pending.AllowedCommands))
	for i, commandType := range pending.AllowedCommands {
		allowed[i] = string(commandType)
	}
	return PendingInput{
		ID:              pending.ID,
		ActorID:         pending.ActorID,
		Segment:         pending.Segment,
		Phase:           pending.Phase,
		Stage:           pending.Stage,
		Iteration:       pending.Iteration,
		WindowID:        pending.WindowID,
		ReactionRound:   pending.ReactionRound,
		PlanningCycle:   pending.PlanningCycle,
		InputType:       pending.InputType,
		SourceType:      pending.SourceType,
		SourceID:        pending.SourceID,
		AllowedCommands: allowed,
	}
}

func resolutionSnapshot(battle state.Battle, viewerActorID string) *Resolution {
	if battle.ActiveResolutionID == "" {
		return nil
	}
	resolution, ok := battle.Resolutions[battle.ActiveResolutionID]
	if !ok {
		return nil
	}
	snapshot := &Resolution{
		ID:     resolution.ID,
		Origin: resolution.Origin,
		Stage:  resolution.Stage,
	}
	if resolution.Batch.Revealed {
		batch := copyProposalBatch(resolution.Batch)
		snapshot.Batch = &batch
	}
	if window, ok := resolution.Windows[resolution.ActiveWindowID]; ok {
		snapshot.ActiveWindow = interactionWindowSnapshot(window, viewerActorID)
	}
	if resolution.Planning != nil {
		snapshot.Planning = planningSnapshot(*resolution.Planning, viewerActorID)
	}
	return snapshot
}

func planningSnapshot(planning state.PlanningState, viewerActorID string) *Planning {
	actors := make(map[string]PlanningActor, len(planning.Actors))
	for actorID, actor := range planning.Actors {
		view := PlanningActor{
			Participation: actor.Participation,
			ReasonCode:    actor.ReasonCode,
			LockedIn:      actor.LockedIn,
		}
		if actor.RevealedCommitment != nil {
			revealed := copyPlanningCommitment(*actor.RevealedCommitment)
			if actorID != viewerActorID {
				revealed.KeptIndices = nil
			}
			view.Revealed = &revealed
		}
		if actorID == viewerActorID {
			current := state.PlanningCommitmentData{
				Segment:         planning.Segment,
				Cycle:           planning.Cycle,
				FinalDice:       copyRolledDice(actor.FinalDice),
				KeptIndices:     append([]int(nil), actor.KeptIndices...),
				RollsUsed:       actor.RollsUsed,
				MaxRolls:        actor.MaxRolls,
				SelectedAbility: actor.SelectedAbility,
				CommittedCards:  copyStrings(actor.CommittedCards),
				SelectedTargets: copyStrings(actor.SelectedTargets),
				Passed:          actor.Passed,
				LockedIn:        actor.LockedIn,
			}
			view.Current = &current
			view.EligibleTargetIDs = copyStrings(actor.EligibleTargetIDs)
		}
		actors[actorID] = view
	}
	return &Planning{Segment: planning.Segment, Cycle: planning.Cycle, Actors: actors}
}

func interactionWindowSnapshot(
	window state.InteractionWindow,
	viewerActorID string,
) *InteractionWindow {
	allowed := make([]string, len(window.AllowedCommands))
	for i, commandType := range window.AllowedCommands {
		allowed[i] = string(commandType)
	}
	progress := make(map[string]state.InteractionActorStatus, len(window.ActorProgress))
	for actorID, status := range window.ActorProgress {
		progress[actorID] = status
	}
	commitments := make(map[string]state.InteractionCommitment)
	for actorID, commitment := range window.Commitments {
		if window.HiddenCommitments &&
			window.RevealStatus != state.RevealStatusRevealed &&
			actorID != viewerActorID {
			continue
		}
		commitments[actorID] = copyInteractionCommitment(commitment)
	}
	if len(commitments) == 0 {
		commitments = nil
	}
	return &InteractionWindow{
		ID:                  window.ID,
		Opened:              window.Opened,
		Purpose:             window.Purpose,
		Source:              window.Source,
		EligibleActors:      copyStrings(window.EligibleActors),
		RequiredActors:      copyStrings(window.RequiredActors),
		ActorProgress:       progress,
		AllowedCommands:     allowed,
		HiddenCommitments:   window.HiddenCommitments,
		RevealStatus:        window.RevealStatus,
		PassAllowed:         window.PassAllowed,
		Commitments:         commitments,
		ReactionRound:       window.ReactionRound,
		ChainDepth:          window.ChainDepth,
		SuspendedCheckpoint: window.SuspendedCheckpoint,
	}
}

func copyInteractionCommitment(
	commitment state.InteractionCommitment,
) state.InteractionCommitment {
	copied := commitment
	copied.Data.ProposalIDs = copyStrings(commitment.Data.ProposalIDs)
	copied.Data.CardIDs = copyStrings(commitment.Data.CardIDs)
	copied.Data.TargetIDs = copyStrings(commitment.Data.TargetIDs)
	if commitment.Data.Value != nil {
		value := *commitment.Data.Value
		copied.Data.Value = &value
	}
	if commitment.Data.Planning != nil {
		planning := copyPlanningCommitment(*commitment.Data.Planning)
		copied.Data.Planning = &planning
	}
	copied.Data.PlanningAdjustments = append(
		[]state.PlanningAdjustment(nil),
		commitment.Data.PlanningAdjustments...,
	)
	copied.Data.DamageReactions = append(
		[]state.DamageReaction(nil),
		commitment.Data.DamageReactions...,
	)
	return copied
}

func copyProposalBatch(batch state.ProposalBatch) state.ProposalBatch {
	copied := batch
	copied.Proposals = make([]state.Proposal, len(batch.Proposals))
	for i, proposal := range batch.Proposals {
		copied.Proposals[i] = proposal
		if proposal.Data.Amount != nil {
			amount := *proposal.Data.Amount
			copied.Proposals[i].Data.Amount = &amount
		}
		if proposal.Data.Selection != nil {
			selection := *proposal.Data.Selection
			selection.OptionIDs = copyStrings(proposal.Data.Selection.OptionIDs)
			copied.Proposals[i].Data.Selection = &selection
		}
		if proposal.Data.Roll != nil {
			roll := *proposal.Data.Roll
			roll.Dice = copyRolledDice(proposal.Data.Roll.Dice)
			copied.Proposals[i].Data.Roll = &roll
		}
		if proposal.Data.Planning != nil {
			planning := copyPlanningCommitment(*proposal.Data.Planning)
			copied.Proposals[i].Data.Planning = &planning
		}
	}
	return copied
}

func copyPlanningCommitment(value state.PlanningCommitmentData) state.PlanningCommitmentData {
	value.FinalDice = copyRolledDice(value.FinalDice)
	value.KeptIndices = append([]int(nil), value.KeptIndices...)
	value.CommittedCards = copyStrings(value.CommittedCards)
	value.SelectedTargets = copyStrings(value.SelectedTargets)
	return value
}

func planningProposalsForViewer(
	values []state.PlanningProposal,
	viewerActorID string,
) []state.PlanningProposal {
	if values == nil {
		return nil
	}
	copied := make([]state.PlanningProposal, len(values))
	for i, value := range values {
		copied[i] = value
		copied[i].Commitment = copyPlanningCommitment(value.Commitment)
		if value.ActorID != viewerActorID {
			copied[i].Commitment.KeptIndices = nil
		}
	}
	return copied
}

func diceVisibleToViewer(battle state.Battle, actorID string, viewerActorID string) bool {
	if actorID == viewerActorID {
		return true
	}
	return battle.Flow.Segment != segment.Offensive && battle.Flow.Segment != segment.Defensive
}

func diceRollStateSnapshot(roll *state.RollState) *DiceRollState {
	if roll == nil {
		return nil
	}

	return &DiceRollState{
		RequestID:      roll.RequestID,
		Segment:        roll.Segment,
		Pool:           roll.Pool,
		SourceType:     roll.SourceType,
		SourceID:       roll.SourceID,
		Dice:           copyRolledDice(roll.Dice),
		KeptIndices:    append([]int(nil), roll.KeptIndices...),
		RollsUsed:      roll.RollsUsed,
		MaxRolls:       roll.MaxRolls,
		RollsRemaining: roll.MaxRolls - roll.RollsUsed,
		Combinations:   append([]string(nil), roll.Combinations...),
		SymbolCounts:   copySymbolCounts(roll.SymbolCounts),
		Complete:       roll.Complete,
	}
}

func copyRolledDice(values []state.RolledDie) []state.RolledDie {
	copied := make([]state.RolledDie, len(values))
	for i, value := range values {
		copied[i] = value
		copied[i].Symbols = copyStrings(value.Symbols)
	}
	return copied
}

func copyStrings(values []string) []string {
	if values == nil {
		return nil
	}
	return append([]string{}, values...)
}

func copySymbolCounts(values map[string]int) map[string]int {
	if values == nil {
		return nil
	}
	copied := make(map[string]int, len(values))
	for key, value := range values {
		copied[key] = value
	}
	return copied
}
