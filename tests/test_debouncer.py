from src.debouncer import debounce_speaker_ids
class TestDebounceSpeakerIDs:
    def test_empty_input(self):
        assert debounce_speaker_ids([]) == []
    def test_min_hold_frames_one_returns_original(self):
        ids = [0,0,1,1,0]
        assert debounce_speaker_ids(ids, min_hold_frames=1) == ids
    
    def test_short_middle_run_replaced_by_previous_stable(self):
        ids = [0] * 20 + [1] * 3 + [0] * 20
        result = debounce_speaker_ids(ids, min_hold_frames=10)
        assert result == [0] * 43

    def test_first_short_run_replaced_by_next_stable(self):
        ids = [1] * 3 + [0] * 20
        result = debounce_speaker_ids(ids, min_hold_frames=10)
        assert result == [0] * 23

    def test_none_runs_are_never_modified(self):
        ids = [None] * 5 + [0] * 20
        result = debounce_speaker_ids(ids, min_hold_frames=10)
        assert result == ids

    def test_short_run_with_no_stable_neighbors_is_left_unchanged(self):
        ids = [1] * 3 + [2] * 4
        result = debounce_speaker_ids(ids, min_hold_frames=10)
        assert result == ids

    def test_multiple_short_runs_between_stable_runs(self):
        ids = [0] * 20 + [1] * 2 + [2] * 3 + [0] * 20
        result = debounce_speaker_ids(ids, min_hold_frames=10)
        assert result == [0] * 45