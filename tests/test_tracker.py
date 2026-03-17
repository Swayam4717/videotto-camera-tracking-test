"""Basic tests for the face tracking module."""

from src.tracker import track_face_crop


class TestTrackFaceCropBasics:
    """Basic sanity tests for track_face_crop."""

    def test_empty_input(self):
        """Empty bbox list returns empty output."""
        compressed, scene_cuts = track_face_crop([])
        assert compressed == []
        assert scene_cuts == []

    def test_single_frame_with_face(self):
        """One frame with a face returns one crop position."""
        # Face centered at (320, 180) in a 640x360 frame
        bboxes = [(300, 160, 340, 200)]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        assert len(compressed) == 1
        assert compressed[0][2] == 1  # frame count
        assert compressed[0][0] > 0   # valid x coordinate
        assert compressed[0][1] > 0   # valid y coordinate
        assert scene_cuts == []

    def test_no_face_before_first_detection(self):
        """Frames with None bbox before first face return (-1, -1) sentinel."""
        bboxes = [None, None, None, (300, 160, 340, 200), (300, 160, 340, 200)]
        compressed, scene_cuts = track_face_crop(bboxes, video_width=640, video_height=360)

        # First segment should be the no-face sentinel
        assert compressed[0][0] == -1
        assert compressed[0][1] == -1
        assert compressed[0][2] == 3  # 3 no-face frames
    def test_holds_crop_when_face_stays_inside_deadzone(self):
        """Crop should not move when face stays inside the deadzone."""
        bboxes = [
            (300, 160, 340,200), # center = (320,180) -- Initializes crop
            (304, 160, 344, 200), # center = (324,180) -- Still inside deadzone
        ]
        compressed, scene_cuts = track_face_crop(
            bboxes, 
            video_width= 640, 
            video_height= 360, 
            pixel_tolerance=0
        )
        assert scene_cuts == []
        assert len(compressed) == 1
        assert compressed[0] == [320.0, 180.0, 2]
    def test_moves_crop_when_face_exits_deadzone(self):
        """Crop should move when face exits the deadzone."""
        bboxes =[
            (300,160,340,200), # center = (320,180)
            (360,160,400,200),# center = (380,180) -- Exits the deadzone
        ]
        compressed, scene_cuts = track_face_crop(
            bboxes,
            video_width=640,
            video_height=360,
            pixel_tolerance= 0
        )
        assert scene_cuts == []
        assert len(compressed) == 2
        assert compressed[0] == [320.0, 180.0, 1]
        assert compressed[1][0] > 320.0 
    def test_scene_cut_snaps_crop_immediately(self):
        """Scene boundaries should trigger an instant snap, not a smooth move."""
        bboxes = [
            (300, 160, 340, 200),  # center = (320, 180)
            (460, 160, 500, 200),  # center = (480, 180)
        ]
        face_scenes = [(1, 10)]

        compressed, scene_cuts = track_face_crop(
            bboxes,
            video_width=640,
            video_height=360,
            face_scenes=face_scenes,
            pixel_tolerance=0,
        )

        assert scene_cuts == [1]
        assert len(compressed) == 2
        assert compressed[0] == [320.0, 180.0, 1]
        assert compressed[1] == [480.0, 180.0, 1]
    def test_speaker_switch_snaps_crop_immediately(self):
        """Speaker switches should trigger an instant snap, not a smooth move."""
        bboxes = [
            (300, 160, 340, 200),  # center = (320, 180)
            (460, 160, 500, 200),  # center = (480, 180)
        ]
        speaker_track_ids = [1, 2]

        compressed, scene_cuts = track_face_crop(
            bboxes,
            video_width=640,
            video_height=360,
            speaker_track_ids=speaker_track_ids,
            min_speaker_hold_frames=1,  # disable debouncing for this test
            pixel_tolerance=0,
        )

        assert scene_cuts == [1]
        assert len(compressed) == 2
        assert compressed[0] == [320.0, 180.0, 1]
        assert compressed[1] == [480.0, 180.0, 1]

